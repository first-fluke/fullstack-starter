// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, unused_import, invalid_annotation_target, unnecessary_import

import 'package:freezed_annotation/freezed_annotation.dart';

part 'passkey_authentication_options_request.freezed.dart';
part 'passkey_authentication_options_request.g.dart';

@Freezed()
abstract class PasskeyAuthenticationOptionsRequest
    with _$PasskeyAuthenticationOptionsRequest {
  const factory PasskeyAuthenticationOptionsRequest({required String email}) =
      _PasskeyAuthenticationOptionsRequest;

  factory PasskeyAuthenticationOptionsRequest.fromJson(
    Map<String, Object?> json,
  ) => _$PasskeyAuthenticationOptionsRequestFromJson(json);
}
