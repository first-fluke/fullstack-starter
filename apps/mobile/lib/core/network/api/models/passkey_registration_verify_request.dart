// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, unused_import, invalid_annotation_target, unnecessary_import

import 'package:freezed_annotation/freezed_annotation.dart';

part 'passkey_registration_verify_request.freezed.dart';
part 'passkey_registration_verify_request.g.dart';

@Freezed()
abstract class PasskeyRegistrationVerifyRequest
    with _$PasskeyRegistrationVerifyRequest {
  const factory PasskeyRegistrationVerifyRequest({
    @JsonKey(name: 'ceremony_id') required String ceremonyId,
    required Map<String, dynamic> credential,
  }) = _PasskeyRegistrationVerifyRequest;

  factory PasskeyRegistrationVerifyRequest.fromJson(
    Map<String, Object?> json,
  ) => _$PasskeyRegistrationVerifyRequestFromJson(json);
}
