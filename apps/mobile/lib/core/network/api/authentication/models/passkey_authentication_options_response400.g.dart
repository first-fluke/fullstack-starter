// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'passkey_authentication_options_response400.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

PasskeyAuthenticationOptionsResponse400
_$PasskeyAuthenticationOptionsResponse400FromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['status_code', 'detail'],
    disallowNullValues: const ['status_code', 'detail', 'extra'],
  );
  return PasskeyAuthenticationOptionsResponse400(
    statusCode: PasskeyAuthenticationOptionsResponse400._readStatusCode(
      json['status_code'],
    ),
    detail: json['detail'] as String,
    extra: json['extra'] as Map<String, dynamic>?,
    additionalProperties:
        PasskeyAuthenticationOptionsResponse400._extras(
              json,
              'additionalProperties',
            ) ==
            null
        ? const {}
        : PasskeyAuthenticationOptionsResponse400._readExtras(
            PasskeyAuthenticationOptionsResponse400._extras(
              json,
              'additionalProperties',
            ),
          ),
  );
}

Map<String, dynamic> _$PasskeyAuthenticationOptionsResponse400ToJson(
  PasskeyAuthenticationOptionsResponse400 instance,
) => <String, dynamic>{
  'status_code': ?PasskeyAuthenticationOptionsResponse400._writeStatusCode(
    instance.statusCode,
  ),
  'detail': instance.detail,
  'extra': ?instance.extra,
};
