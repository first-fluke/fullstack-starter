// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'passkey_authentication_verify_request.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_PasskeyAuthenticationVerifyRequest
_$PasskeyAuthenticationVerifyRequestFromJson(Map<String, dynamic> json) =>
    _PasskeyAuthenticationVerifyRequest(
      ceremonyId: json['ceremony_id'] as String,
      credential: json['credential'] as Map<String, dynamic>,
    );

Map<String, dynamic> _$PasskeyAuthenticationVerifyRequestToJson(
  _PasskeyAuthenticationVerifyRequest instance,
) => <String, dynamic>{
  'ceremony_id': instance.ceremonyId,
  'credential': instance.credential,
};
