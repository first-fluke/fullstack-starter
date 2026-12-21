// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'register_response400.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

RegisterResponse400 _$RegisterResponse400FromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['status_code', 'detail'],
    disallowNullValues: const ['status_code', 'detail', 'extra'],
  );
  return RegisterResponse400(
    statusCode: RegisterResponse400._readStatusCode(json['status_code']),
    detail: json['detail'] as String,
    extra: json['extra'] as Map<String, dynamic>?,
    additionalProperties:
        RegisterResponse400._extras(json, 'additionalProperties') == null
        ? const {}
        : RegisterResponse400._readExtras(
            RegisterResponse400._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$RegisterResponse400ToJson(
  RegisterResponse400 instance,
) => <String, dynamic>{
  'status_code': ?RegisterResponse400._writeStatusCode(instance.statusCode),
  'detail': instance.detail,
  'extra': ?instance.extra,
};
