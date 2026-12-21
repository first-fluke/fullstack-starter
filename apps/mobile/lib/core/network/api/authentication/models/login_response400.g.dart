// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'login_response400.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

LoginResponse400 _$LoginResponse400FromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['status_code', 'detail'],
    disallowNullValues: const ['status_code', 'detail', 'extra'],
  );
  return LoginResponse400(
    statusCode: LoginResponse400._readStatusCode(json['status_code']),
    detail: json['detail'] as String,
    extra: json['extra'] as Map<String, dynamic>?,
    additionalProperties:
        LoginResponse400._extras(json, 'additionalProperties') == null
        ? const {}
        : LoginResponse400._readExtras(
            LoginResponse400._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$LoginResponse400ToJson(LoginResponse400 instance) =>
    <String, dynamic>{
      'status_code': ?LoginResponse400._writeStatusCode(instance.statusCode),
      'detail': instance.detail,
      'extra': ?instance.extra,
    };
