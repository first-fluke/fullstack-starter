// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, unused_import, invalid_annotation_target, unnecessary_import

import 'package:freezed_annotation/freezed_annotation.dart';

part 'passkey_authentication_verify_request.freezed.dart';
part 'passkey_authentication_verify_request.g.dart';

@Freezed()
abstract class PasskeyAuthenticationVerifyRequest
    with _$PasskeyAuthenticationVerifyRequest {
  const factory PasskeyAuthenticationVerifyRequest({
    @JsonKey(name: 'ceremony_id') required String ceremonyId,
    required Map<String, dynamic> credential,
  }) = _PasskeyAuthenticationVerifyRequest;

  factory PasskeyAuthenticationVerifyRequest.fromJson(
    Map<String, Object?> json,
  ) => _$PasskeyAuthenticationVerifyRequestFromJson(json);
}
