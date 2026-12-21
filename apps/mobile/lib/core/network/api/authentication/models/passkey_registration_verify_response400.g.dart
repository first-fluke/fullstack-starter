// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'passkey_registration_verify_response400.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

PasskeyRegistrationVerifyResponse400
_$PasskeyRegistrationVerifyResponse400FromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['status_code', 'detail'],
    disallowNullValues: const ['status_code', 'detail', 'extra'],
  );
  return PasskeyRegistrationVerifyResponse400(
    statusCode: PasskeyRegistrationVerifyResponse400._readStatusCode(
      json['status_code'],
    ),
    detail: json['detail'] as String,
    extra: json['extra'] as Map<String, dynamic>?,
    additionalProperties:
        PasskeyRegistrationVerifyResponse400._extras(
              json,
              'additionalProperties',
            ) ==
            null
        ? const {}
        : PasskeyRegistrationVerifyResponse400._readExtras(
            PasskeyRegistrationVerifyResponse400._extras(
              json,
              'additionalProperties',
            ),
          ),
  );
}

Map<String, dynamic> _$PasskeyRegistrationVerifyResponse400ToJson(
  PasskeyRegistrationVerifyResponse400 instance,
) => <String, dynamic>{
  'status_code': ?PasskeyRegistrationVerifyResponse400._writeStatusCode(
    instance.statusCode,
  ),
  'detail': instance.detail,
  'extra': ?instance.extra,
};
