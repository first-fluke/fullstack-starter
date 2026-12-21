import 'dart:convert';
import 'dart:io';

/// Writes a copy of the API's OpenAPI document that swagger_parser can map.
///
/// The `gen:api` mise task runs it as
/// `dart run tool/normalize_openapi.dart <input> <output>` before
/// swagger_parser.
///
/// swagger_parser maps every schema to a single Dart value type, and it
/// stops on a `type` list that names more than one non-null type. Litestar's
/// built-in validation error response declares its `extra` field as
/// `["null", "object", "array"]`. This removes such a `type` list, which
/// widens the schema to any JSON value. Everything else is copied unchanged.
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

Object? _normalize(Object? node) => switch (node) {
  final Map<String, Object?> map => {
    for (final MapEntry(:key, :value) in map.entries)
      if (key != 'type' || !_isMultiType(value)) key: _normalize(value),
  },
  final List<Object?> list => [for (final item in list) _normalize(item)],
  _ => node,
};

bool _isMultiType(Object? type) =>
    type is List<Object?> && type.where((name) => name != 'null').length > 1;
