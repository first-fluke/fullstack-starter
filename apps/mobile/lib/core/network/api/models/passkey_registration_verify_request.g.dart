// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'passkey_registration_verify_request.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_PasskeyRegistrationVerifyRequest _$PasskeyRegistrationVerifyRequestFromJson(
  Map<String, dynamic> json,
) => _PasskeyRegistrationVerifyRequest(
  ceremonyId: json['ceremony_id'] as String,
  credential: json['credential'] as Map<String, dynamic>,
);

Map<String, dynamic> _$PasskeyRegistrationVerifyRequestToJson(
  _PasskeyRegistrationVerifyRequest instance,
) => <String, dynamic>{
  'ceremony_id': instance.ceremonyId,
  'credential': instance.credential,
};
