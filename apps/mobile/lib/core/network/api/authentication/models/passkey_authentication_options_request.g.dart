// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'passkey_authentication_options_request.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

PasskeyAuthenticationOptionsRequest
_$PasskeyAuthenticationOptionsRequestFromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['email'],
    disallowNullValues: const ['email'],
  );
  return PasskeyAuthenticationOptionsRequest(
    email: json['email'] as String,
    additionalProperties:
        PasskeyAuthenticationOptionsRequest._extras(
              json,
              'additionalProperties',
            ) ==
            null
        ? const {}
        : PasskeyAuthenticationOptionsRequest._readExtras(
            PasskeyAuthenticationOptionsRequest._extras(
              json,
              'additionalProperties',
            ),
          ),
  );
}

Map<String, dynamic> _$PasskeyAuthenticationOptionsRequestToJson(
  PasskeyAuthenticationOptionsRequest instance,
) => <String, dynamic>{'email': instance.email};
