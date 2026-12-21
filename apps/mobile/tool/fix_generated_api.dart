import 'dart:convert';
import 'dart:io';

/// Fixes the analyzer findings that `dart fix` leaves in the generated API
/// client, so the swagger_parser output meets this package's lint rules
/// without ignore comments.
///
/// The `gen:api` mise task (scripts/gen-api.sh) runs
/// `dart run tool/fix_generated_api.dart lib/core/network/api` after
/// build_runner. Each pass runs `dart fix --apply` and `dart format`, then
/// `dart analyze --format=json`, and rewrites the code behind each finding:
///
/// * `public_member_api_docs`: adds a doc comment above the declaration, or
///   a documented `this;` body for a primary constructor.
/// * `strict_raw_type`: adds `Object?` type arguments.
/// * `cast_nullable_to_non_nullable`: adds `!` to the cast operand.
/// * `non_constant_identifier_names`: renames the identifier to lower camel
///   case throughout its file.
/// * `no_leading_underscores_for_local_identifiers`: renames the local
///   variable to a free name without the underscore.
/// * `specify_nonobvious_property_types`: writes a `Null` annotation as
///   `Never?`, the same type.
/// * `lines_longer_than_80_chars`: splits a long string literal in two.
///
/// It stops once the analyzer reports nothing. It exits with status 1 when a
/// finding remains that it cannot fix, so a generator update cannot slip lint
/// findings into the checked-in client.
Future<void> main(List<String> args) async {
  if (args.length != 1) {
    stderr.writeln('Usage: dart run tool/fix_generated_api.dart <directory>');
    exitCode = 64;
    return;
  }
  final directory = args.single;
  for (var pass = 1; pass <= _maxPasses; pass++) {
    await _dart(['fix', '--apply', directory]);
    await _dart(['format', directory]);
    final findings = await _analyze(directory);
    if (findings.isEmpty) {
      stdout.writeln('fix_generated_api: no findings after pass $pass.');
      return;
    }
    stdout.writeln('fix_generated_api: pass $pass, ${findings.length} found.');
    final unfixable = await _fixAll(findings);
    if (unfixable.isNotEmpty) {
      for (final finding in unfixable) {
        stderr.writeln(
          'Cannot fix ${finding.code} at '
          '${finding.file}:${finding.line}:${finding.column}',
        );
      }
      exitCode = 1;
      return;
    }
  }
  stderr.writeln('fix_generated_api: findings remain after $_maxPasses.');
  exitCode = 1;
}

const _maxPasses = 6;

typedef _Finding = ({
  String code,
  String file,
  int offset,
  int length,
  int line,
  int column,
});

typedef _Edit = ({int offset, int length, String text});

Future<void> _dart(List<String> arguments) async {
  final result = await Process.run('dart', arguments);
  if (result.exitCode != 0) {
    stderr
      ..write(result.stdout)
      ..write(result.stderr);
    throw ProcessException(
      'dart',
      arguments,
      'Exited with ${result.exitCode}',
      result.exitCode,
    );
  }
}

Future<List<_Finding>> _analyze(String directory) async {
  final arguments = ['analyze', '--format=json', directory];
  final result = await Process.run('dart', arguments);
  final output = result.stdout as String;
  final start = output.indexOf('{');
  if (start < 0) {
    if (result.exitCode == 0) return const [];
    stderr
      ..write(output)
      ..write(result.stderr);
    throw ProcessException(
      'dart',
      arguments,
      'No JSON report',
      result.exitCode,
    );
  }
  final report = jsonDecode(output.substring(start)) as Map<String, Object?>;
  final diagnostics = report['diagnostics']! as List<Object?>;
  return [
    for (final diagnostic in diagnostics.cast<Map<String, Object?>>())
      _toFinding(diagnostic),
  ];
}

_Finding _toFinding(Map<String, Object?> diagnostic) {
  final location = diagnostic['location']! as Map<String, Object?>;
  final range = location['range']! as Map<String, Object?>;
  final start = range['start']! as Map<String, Object?>;
  final end = range['end']! as Map<String, Object?>;
  final offset = start['offset']! as int;
  return (
    code: diagnostic['code']! as String,
    file: location['file']! as String,
    offset: offset,
    length: (end['offset']! as int) - offset,
    line: start['line']! as int,
    column: start['column']! as int,
  );
}

Future<List<_Finding>> _fixAll(List<_Finding> findings) async {
  final byFile = <String, List<_Finding>>{};
  for (final finding in findings) {
    (byFile[finding.file] ??= []).add(finding);
  }
  final unfixable = <_Finding>[];
  for (final MapEntry(key: path, value: fileFindings) in byFile.entries) {
    final file = File(path);
    final source = await file.readAsString();
    final (:text, :failed) = _fixSource(source, fileFindings);
    unfixable.addAll(failed);
    if (text != source) {
      await file.writeAsString(text);
    }
  }
  return unfixable;
}

({String text, List<_Finding> failed}) _fixSource(
  String source,
  List<_Finding> findings,
) {
  final lines = source.split('\n');
  final lineStarts = <int>[0];
  for (final line in lines) {
    lineStarts.add(lineStarts.last + line.length + 1);
  }
  final edits = <_Edit>[];
  final docOffsets = <int>{};
  final renames = <String, String>{};
  final failed = <_Finding>[];
  for (final finding in findings) {
    final token = source.substring(
      finding.offset,
      finding.offset + finding.length,
    );
    final code = finding.code;
    if (code == 'public_member_api_docs') {
      final edit = _docEdit(lines, lineStarts, finding, token);
      final typeHeader = _isTypeHeader(lines, finding);
      final documented = _isDocumented(lines, finding);
      if (!(typeHeader && documented) && docOffsets.add(edit.offset)) {
        edits.add(edit);
      } else if (typeHeader) {
        // The class is documented, so the finding is for its primary
        // constructor, which takes its doc comment on a `this;` body.
        final body = _primaryConstructorDocEdit(source, lines, finding);
        if (body == null) {
          failed.add(finding);
        } else if (docOffsets.add(body.offset)) {
          edits.add(body);
        }
      }
    } else if (code == 'no_leading_underscores_for_local_identifiers') {
      final renamed = renames[token] ?? _localName(token, source, renames);
      if (renamed == null) {
        failed.add(finding);
      } else {
        renames[token] = renamed;
      }
    } else if (code == 'specify_nonobvious_property_types') {
      // The lint does not take `Null` as an annotation. `Never?` is the
      // same type.
      final match = _nullTypedVariable.firstMatch(token);
      if (match == null) {
        failed.add(finding);
      } else {
        final offset = finding.offset + match.group(1)!.length;
        edits.add((offset: offset, length: 4, text: 'Never?'));
      }
    } else if (code == 'strict_raw_type') {
      final arguments = switch (token) {
        'Map' => '<Object?, Object?>',
        'Iterable' || 'List' || 'Set' => '<Object?>',
        _ => null,
      };
      if (arguments == null) {
        failed.add(finding);
      } else {
        final end = finding.offset + finding.length;
        edits.add((offset: end, length: 0, text: arguments));
      }
    } else if (code == 'cast_nullable_to_non_nullable') {
      final operandEnd = _castOperandEnd(token);
      if (operandEnd == null) {
        failed.add(finding);
      } else {
        final offset = finding.offset + operandEnd;
        edits.add((offset: offset, length: 0, text: '!'));
      }
    } else if (code == 'non_constant_identifier_names') {
      if (renames.containsKey(token)) continue;
      final renamed = _lowerCamelCase(token);
      if (renamed == null || _identifier(renamed).hasMatch(source)) {
        failed.add(finding);
      } else {
        renames[token] = renamed;
      }
    } else if (code == 'lines_longer_than_80_chars') {
      final edit = _splitStringEdit(lines, lineStarts, finding);
      if (edit == null) {
        failed.add(finding);
      } else {
        edits.add(edit);
      }
    } else {
      failed.add(finding);
    }
  }
  edits.sort((a, b) => b.offset.compareTo(a.offset));
  var text = source;
  for (final edit in edits) {
    text = text.replaceRange(edit.offset, edit.offset + edit.length, edit.text);
  }
  for (final MapEntry(key: from, value: to) in renames.entries) {
    text = text.replaceAll(_identifier(from), to);
  }
  return (text: text, failed: failed);
}

/// Inserts a doc comment above the declaration that holds [finding], before
/// any annotations on the lines above it.
_Edit _docEdit(
  List<String> lines,
  List<int> lineStarts,
  _Finding finding,
  String token,
) {
  final index = finding.line - 1;
  final start = _declarationStart(lines, index);
  final indent = ' ' * _indentOf(lines[start]);
  final prefix = lines[index].substring(0, finding.column - 1);
  final doc = _docText(prefix, token);
  return (offset: lineStarts[start], length: 0, text: '$indent/// $doc\n');
}

final _typeHeaderPrefix = RegExp(r'\b(?:class|enum|mixin)\s+(?:const\s+)?$');

final _nullTypedVariable = RegExp(
  r'^((?:(?:const|final|late|static|var)\s+)*)Null\s+[A-Za-z_$][\w$]*$',
);

bool _isTypeHeader(List<String> lines, _Finding finding) {
  final prefix = lines[finding.line - 1].substring(0, finding.column - 1);
  return _typeHeaderPrefix.hasMatch(prefix);
}

bool _isDocumented(List<String> lines, _Finding finding) {
  final start = _declarationStart(lines, finding.line - 1);
  return start > 0 && lines[start - 1].trimLeft().startsWith('///');
}

/// Adds `this;`, an empty primary constructor body with a doc comment, as
/// the first member of the class whose header holds [finding].
_Edit? _primaryConstructorDocEdit(
  String source,
  List<String> lines,
  _Finding finding,
) {
  final nameEnd = finding.offset + finding.length;
  final header = RegExp(r'^\s*(?:<[^{(]*>)?\s*\(')
      .matchAsPrefix(source.substring(nameEnd));
  if (header == null) return null;
  final bodyOpen = _bodyOpen(source, nameEnd + header.end - 1);
  if (bodyOpen == null) return null;
  final indent = ' ' * (_indentOf(lines[finding.line - 1]) + 2);
  return (
    offset: bodyOpen + 1,
    length: 0,
    text: '\n$indent/// Creates a new instance.\n${indent}this;\n',
  );
}

/// Returns the offset of the `{` that opens the class body after the
/// primary constructor parameters that start at [paren], or null when the
/// class has no body.
int? _bodyOpen(String source, int paren) {
  var depth = 0;
  var closed = false;
  for (var i = paren; i < source.length; i++) {
    final char = source[i];
    if (source.startsWith('//', i)) {
      final end = source.indexOf('\n', i);
      if (end < 0) return null;
      i = end;
    } else if (source.startsWith('/*', i)) {
      final end = source.indexOf('*/', i);
      if (end < 0) return null;
      i = end + 1;
    } else if (char == "'" || char == '"') {
      final end = _stringEnd(source, i);
      if (end == null) return null;
      i = end;
    } else if ('([{'.contains(char)) {
      if (closed && depth == 0) return char == '{' ? i : null;
      depth++;
    } else if (')]}'.contains(char)) {
      depth--;
      if (depth == 0) closed = true;
    } else if (closed && depth == 0 && char == ';') {
      return null;
    }
  }
  return null;
}

/// Returns the offset of the quote that closes the string literal opened at
/// [open].
int? _stringEnd(String source, int open) {
  final quote = source[open];
  final triple = quote * 3;
  if (source.startsWith(triple, open)) {
    final end = source.indexOf(triple, open + 3);
    return end < 0 ? null : end + 2;
  }
  for (var i = open + 1; i < source.length; i++) {
    if (source[i] == r'\') {
      i++;
    } else if (source[i] == quote) {
      return i;
    } else if (source[i] == '\n') {
      return null;
    }
  }
  return null;
}

/// Returns a name for the local variable [token] without its leading
/// underscores that no other identifier in [source] uses.
String? _localName(String token, String source, Map<String, String> renames) {
  final stripped = token.replaceFirst(RegExp('^_+'), '');
  if (!RegExp(r'^[a-z]').hasMatch(stripped)) return null;
  for (final name in [stripped, 'effective${_capitalize(stripped)}']) {
    final taken =
        _identifier(name).hasMatch(source) || renames.containsValue(name);
    if (!taken) return name;
  }
  return null;
}

String _docText(String prefix, String token) {
  if (_typeHeaderPrefix.hasMatch(prefix)) {
    return 'Generated from the OpenAPI document.';
  }
  if (token == 'toJson') return 'Encodes this value as JSON.';
  if (token == 'fromJson') return 'Decodes an instance from JSON.';
  final namedLikeType =
      RegExp(r'^\s*(?:const\s+)?$').hasMatch(prefix) && _startsUpperCase(token);
  if (token == 'new' || prefix.trimRight().endsWith('factory')) {
    return 'Creates a new instance.';
  }
  if (namedLikeType) return 'Creates a new instance.';
  return 'The `$token` value.';
}

bool _startsUpperCase(String token) =>
    token.isNotEmpty && token[0] != token[0].toLowerCase();

/// Walks up from the line at [index] over the annotations that belong to
/// the same declaration, which dart_style puts on their own lines.
int _declarationStart(List<String> lines, int index) {
  var start = index;
  while (start > 0) {
    final previous = lines[start - 1].trim();
    if (previous.startsWith('@')) {
      start--;
    } else if (previous == ')') {
      final open = _annotationStart(lines, start - 1);
      if (open == null) break;
      start = open;
    } else {
      break;
    }
  }
  return start;
}

/// Returns the first line of the multi-line annotation that ends with the
/// `)` at [closing], or null when that `)` closes something else.
int? _annotationStart(List<String> lines, int closing) {
  final indent = _indentOf(lines[closing]);
  for (var i = closing - 1; i >= 0; i--) {
    final line = lines[i];
    if (line.trim().isEmpty || _indentOf(line) != indent) continue;
    return line.trimLeft().startsWith('@') ? i : null;
  }
  return null;
}

int _indentOf(String line) => line.length - line.trimLeft().length;

/// Returns the end of the operand of the cast `operand as Type`.
int? _castOperandEnd(String cast) {
  var depth = 0;
  for (var i = 0; i < cast.length; i++) {
    final char = cast[i];
    if ('([{'.contains(char)) {
      depth++;
    } else if (')]}'.contains(char)) {
      depth--;
    } else if (depth == 0 && cast.startsWith(' as ', i)) {
      return i;
    }
  }
  return null;
}

String? _lowerCamelCase(String name) {
  final match = RegExp(r'^(_*)([a-z][A-Za-z0-9]*)((?:_[A-Za-z0-9]+)+)$')
      .firstMatch(name);
  if (match == null) return null;
  final words = match.group(3)!.split('_').where((word) => word.isNotEmpty);
  return '${match.group(1)}${match.group(2)}${words.map(_capitalize).join()}';
}

String _capitalize(String word) =>
    '${word[0].toUpperCase()}${word.substring(1)}';

RegExp _identifier(String name) =>
    RegExp('(?<![A-Za-z0-9_\$])${RegExp.escape(name)}(?![A-Za-z0-9_\$])');

/// Splits the single-quoted string literal on the line of [finding] at the
/// last space that keeps the first part within 80 columns.
_Edit? _splitStringEdit(
  List<String> lines,
  List<int> lineStarts,
  _Finding finding,
) {
  final index = finding.line - 1;
  final line = lines[index];
  final open = line.indexOf("'");
  if (open < 0) return null;
  final raw = open > 0 && line[open - 1] == 'r';
  var depth = 0;
  int? split;
  for (var i = open + 1; i < line.length; i++) {
    final char = line[i];
    if (!raw && char == r'\') {
      i++;
    } else if (!raw && depth == 0 && line.startsWith(r'${', i)) {
      depth++;
      i++;
    } else if (depth > 0 && char == '{') {
      depth++;
    } else if (depth > 0 && char == '}') {
      depth--;
    } else if (depth == 0 && char == "'") {
      if (split == null) return null;
      final quote = raw ? "' r'" : "' '";
      return (offset: lineStarts[index] + split, length: 0, text: quote);
    } else if (depth == 0 && char == ' ' && i + 2 <= 80) {
      split = i + 1;
    }
  }
  return null;
}
