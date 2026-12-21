// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'register_request.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

RegisterRequest _$RegisterRequestFromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['email', 'password'],
    disallowNullValues: const ['email', 'password'],
  );
  return RegisterRequest(
    email: json['email'] as String,
    password: json['password'] as String,
    name: json['name'] as String?,
    additionalProperties:
        RegisterRequest._extras(json, 'additionalProperties') == null
        ? const {}
        : RegisterRequest._readExtras(
            RegisterRequest._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$RegisterRequestToJson(RegisterRequest instance) =>
    <String, dynamic>{
      'email': instance.email,
      'password': instance.password,
      'name': ?instance.name,
    };
