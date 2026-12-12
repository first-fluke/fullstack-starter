// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, unused_import, invalid_annotation_target, unnecessary_import

import 'package:freezed_annotation/freezed_annotation.dart';

part 'o_auth_exchange_request.freezed.dart';
part 'o_auth_exchange_request.g.dart';

@Freezed()
abstract class OAuthExchangeRequest with _$OAuthExchangeRequest {
  const factory OAuthExchangeRequest({
    required String code,
    @JsonKey(name: 'code_verifier') String? codeVerifier,
  }) = _OAuthExchangeRequest;

  factory OAuthExchangeRequest.fromJson(Map<String, Object?> json) =>
      _$OAuthExchangeRequestFromJson(json);
}
