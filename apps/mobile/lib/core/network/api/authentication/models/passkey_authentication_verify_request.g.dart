// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'passkey_authentication_verify_request.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

PasskeyAuthenticationVerifyRequest _$PasskeyAuthenticationVerifyRequestFromJson(
  Map<String, dynamic> json,
) {
  $checkKeys(
    json,
    requiredKeys: const ['ceremony_id', 'credential'],
    disallowNullValues: const ['ceremony_id', 'credential'],
  );
  return PasskeyAuthenticationVerifyRequest(
    ceremonyId: json['ceremony_id'] as String,
    credential: json['credential'] as Map<String, dynamic>,
    additionalProperties:
        PasskeyAuthenticationVerifyRequest._extras(
              json,
              'additionalProperties',
            ) ==
            null
        ? const {}
        : PasskeyAuthenticationVerifyRequest._readExtras(
            PasskeyAuthenticationVerifyRequest._extras(
              json,
              'additionalProperties',
            ),
          ),
  );
}

Map<String, dynamic> _$PasskeyAuthenticationVerifyRequestToJson(
  PasskeyAuthenticationVerifyRequest instance,
) => <String, dynamic>{
  'ceremony_id': instance.ceremonyId,
  'credential': instance.credential,
};
