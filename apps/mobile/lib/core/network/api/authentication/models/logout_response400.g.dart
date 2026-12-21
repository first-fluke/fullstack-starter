// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'logout_response400.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

LogoutResponse400 _$LogoutResponse400FromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['status_code', 'detail'],
    disallowNullValues: const ['status_code', 'detail', 'extra'],
  );
  return LogoutResponse400(
    statusCode: LogoutResponse400._readStatusCode(json['status_code']),
    detail: json['detail'] as String,
    extra: json['extra'] as Map<String, dynamic>?,
    additionalProperties:
        LogoutResponse400._extras(json, 'additionalProperties') == null
        ? const {}
        : LogoutResponse400._readExtras(
            LogoutResponse400._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$LogoutResponse400ToJson(LogoutResponse400 instance) =>
    <String, dynamic>{
      'status_code': ?LogoutResponse400._writeStatusCode(instance.statusCode),
      'detail': instance.detail,
      'extra': ?instance.extra,
    };
