// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'oauth_callback_response400.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

OauthCallbackResponse400 _$OauthCallbackResponse400FromJson(
  Map<String, dynamic> json,
) {
  $checkKeys(
    json,
    requiredKeys: const ['status_code', 'detail'],
    disallowNullValues: const ['status_code', 'detail', 'extra'],
  );
  return OauthCallbackResponse400(
    statusCode: OauthCallbackResponse400._readStatusCode(json['status_code']),
    detail: json['detail'] as String,
    extra: json['extra'] as Map<String, dynamic>?,
    additionalProperties:
        OauthCallbackResponse400._extras(json, 'additionalProperties') == null
        ? const {}
        : OauthCallbackResponse400._readExtras(
            OauthCallbackResponse400._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$OauthCallbackResponse400ToJson(
  OauthCallbackResponse400 instance,
) => <String, dynamic>{
  'status_code': ?OauthCallbackResponse400._writeStatusCode(
    instance.statusCode,
  ),
  'detail': instance.detail,
  'extra': ?instance.extra,
};
