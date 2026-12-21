import 'dart:convert';
import 'dart:io';

/// Writes a copy of the API's OpenAPI document that swagger_parser can map.
///
/// The `gen:api` mise task runs it as
/// `dart run tool/normalize_openapi.dart <input> <output>` before
/// swagger_parser. It makes two rewrites that keep the schemas equivalent;
/// everything else is copied unchanged.
///
/// 1. swagger_parser maps every schema to a single Dart value type, and it
///    stops on a `type` list that names more than one non-null type.
///    Litestar's built-in validation error response declares its `extra`
///    field as `["null", "object", "array"]`. Such a `type` list is removed,
///    which widens the schema to any JSON value.
/// 2. Litestar writes the length limits of an optional string beside its
///    `oneOf` of string and null, as for `code_verifier`. swagger_parser
///    then generates a union class, with a variant field typed `Null`,
///    instead of a nullable field. JSON Schema applies such keywords only
///    to values of their type, so they move into the branch of that type.
Future<void> main(List<String> args) async {
  if (args.length != 2) {
    stderr.writeln(
      'Usage: dart run tool/normalize_openapi.dart <input> <output>',
    );
    exitCode = 64;
    return;
  }
  final source = await File(args[0]).readAsString();
  final output = File(args[1]);
  await output.parent.create(recursive: true);
  await output.writeAsString(jsonEncode(_normalize(jsonDecode(source))));
}

/// The validation keywords that apply only to values of one JSON type.
const Map<String, Set<String>> _typeKeywords = {
  'string': {'format', 'maxLength', 'minLength', 'pattern'},
  'integer': _numberKeywords,
  'number': _numberKeywords,
  'array': {'maxItems', 'minItems', 'uniqueItems'},
  'object': {'maxProperties', 'minProperties'},
};

const Set<String> _numberKeywords = {
  'exclusiveMaximum',
  'exclusiveMinimum',
  'format',
  'maximum',
  'minimum',
  'multipleOf',
};

Object? _normalize(Object? node) => switch (node) {
  final Map<String, Object?> map => _normalizeSchema(map),
  final List<Object?> list => [for (final item in list) _normalize(item)],
  _ => node,
};

Map<String, Object?> _normalizeSchema(Map<String, Object?> map) {
  final schema = {
    for (final MapEntry(:key, :value) in map.entries)
      if (key != 'type' || !_isMultiType(value)) key: _normalize(value),
  };
  for (final union in const ['oneOf', 'anyOf']) {
    _moveTypeKeywords(schema, schema[union]);
  }
  return schema;
}

bool _isMultiType(Object? type) =>
    type is List<Object?> && type.where((name) => name != 'null').length > 1;

/// Moves the keywords of [schema] that apply only to the type of the one
/// non-null branch in [branches] into that branch.
void _moveTypeKeywords(Map<String, Object?> schema, Object? branches) {
  if (branches is! List<Object?> || branches.length != 2) return;
  final typed = [
    for (final branch in branches)
      if (branch is Map<String, Object?> && branch['type'] != 'null') branch,
  ];
  final nullBranches = branches.where(
    (branch) =>
        branch is Map<String, Object?> &&
        branch.length == 1 &&
        branch['type'] == 'null',
  );
  if (typed.length != 1 || nullBranches.length != 1) return;
  final branch = typed.single;
  final keywords = _typeKeywords[branch['type']];
  if (keywords == null) return;
  final moved = [
    for (final key in schema.keys)
      if (keywords.contains(key) && !branch.containsKey(key)) key,
  ];
  for (final key in moved) {
    branch[key] = schema.remove(key);
  }
}
