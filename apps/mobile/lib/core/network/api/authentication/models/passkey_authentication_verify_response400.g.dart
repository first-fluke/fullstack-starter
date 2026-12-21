// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'passkey_authentication_verify_response400.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

PasskeyAuthenticationVerifyResponse400
_$PasskeyAuthenticationVerifyResponse400FromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['status_code', 'detail'],
    disallowNullValues: const ['status_code', 'detail', 'extra'],
  );
  return PasskeyAuthenticationVerifyResponse400(
    statusCode: PasskeyAuthenticationVerifyResponse400._readStatusCode(
      json['status_code'],
    ),
    detail: json['detail'] as String,
    extra: json['extra'] as Map<String, dynamic>?,
    additionalProperties:
        PasskeyAuthenticationVerifyResponse400._extras(
              json,
              'additionalProperties',
            ) ==
            null
        ? const {}
        : PasskeyAuthenticationVerifyResponse400._readExtras(
            PasskeyAuthenticationVerifyResponse400._extras(
              json,
              'additionalProperties',
            ),
          ),
  );
}

Map<String, dynamic> _$PasskeyAuthenticationVerifyResponse400ToJson(
  PasskeyAuthenticationVerifyResponse400 instance,
) => <String, dynamic>{
  'status_code': ?PasskeyAuthenticationVerifyResponse400._writeStatusCode(
    instance.statusCode,
  ),
  'detail': instance.detail,
  'extra': ?instance.extra,
};
