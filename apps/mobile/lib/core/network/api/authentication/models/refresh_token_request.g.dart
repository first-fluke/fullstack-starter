// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'refresh_token_request.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

RefreshTokenRequest _$RefreshTokenRequestFromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['refresh_token'],
    disallowNullValues: const ['refresh_token'],
  );
  return RefreshTokenRequest(
    refreshToken: json['refresh_token'] as String,
    additionalProperties:
        RefreshTokenRequest._extras(json, 'additionalProperties') == null
        ? const {}
        : RefreshTokenRequest._readExtras(
            RefreshTokenRequest._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$RefreshTokenRequestToJson(
  RefreshTokenRequest instance,
) => <String, dynamic>{'refresh_token': instance.refreshToken};
