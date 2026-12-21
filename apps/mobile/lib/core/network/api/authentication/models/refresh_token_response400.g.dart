// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'refresh_token_response400.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

RefreshTokenResponse400 _$RefreshTokenResponse400FromJson(
  Map<String, dynamic> json,
) {
  $checkKeys(
    json,
    requiredKeys: const ['status_code', 'detail'],
    disallowNullValues: const ['status_code', 'detail', 'extra'],
  );
  return RefreshTokenResponse400(
    statusCode: RefreshTokenResponse400._readStatusCode(json['status_code']),
    detail: json['detail'] as String,
    extra: json['extra'] as Map<String, dynamic>?,
    additionalProperties:
        RefreshTokenResponse400._extras(json, 'additionalProperties') == null
        ? const {}
        : RefreshTokenResponse400._readExtras(
            RefreshTokenResponse400._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$RefreshTokenResponse400ToJson(
  RefreshTokenResponse400 instance,
) => <String, dynamic>{
  'status_code': ?RefreshTokenResponse400._writeStatusCode(instance.statusCode),
  'detail': instance.detail,
  'extra': ?instance.extra,
};
