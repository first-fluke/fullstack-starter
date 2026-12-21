// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'email_login_request.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

EmailLoginRequest _$EmailLoginRequestFromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['email', 'password'],
    disallowNullValues: const ['email', 'password'],
  );
  return EmailLoginRequest(
    email: json['email'] as String,
    password: json['password'] as String,
    additionalProperties:
        EmailLoginRequest._extras(json, 'additionalProperties') == null
        ? const {}
        : EmailLoginRequest._readExtras(
            EmailLoginRequest._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$EmailLoginRequestToJson(EmailLoginRequest instance) =>
    <String, dynamic>{'email': instance.email, 'password': instance.password};
