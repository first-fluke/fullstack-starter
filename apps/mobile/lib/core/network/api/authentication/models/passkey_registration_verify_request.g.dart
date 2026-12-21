// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'passkey_registration_verify_request.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

PasskeyRegistrationVerifyRequest _$PasskeyRegistrationVerifyRequestFromJson(
  Map<String, dynamic> json,
) {
  $checkKeys(
    json,
    requiredKeys: const ['ceremony_id', 'credential'],
    disallowNullValues: const ['ceremony_id', 'credential'],
  );
  return PasskeyRegistrationVerifyRequest(
    ceremonyId: json['ceremony_id'] as String,
    credential: json['credential'] as Map<String, dynamic>,
    additionalProperties:
        PasskeyRegistrationVerifyRequest._extras(
              json,
              'additionalProperties',
            ) ==
            null
        ? const {}
        : PasskeyRegistrationVerifyRequest._readExtras(
            PasskeyRegistrationVerifyRequest._extras(
              json,
              'additionalProperties',
            ),
          ),
  );
}

Map<String, dynamic> _$PasskeyRegistrationVerifyRequestToJson(
  PasskeyRegistrationVerifyRequest instance,
) => <String, dynamic>{
  'ceremony_id': instance.ceremonyId,
  'credential': instance.credential,
};
