// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint, type=warning, deprecated_member_use, deprecated_member_use_from_same_package
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'o_auth_exchange_request.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// dart format off
T _$identity<T>(T value) => value;

/// @nodoc
mixin _$OAuthExchangeRequest {

 String get code;@JsonKey(name: 'code_verifier') String? get codeVerifier;
/// Create a copy of OAuthExchangeRequest
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$OAuthExchangeRequestCopyWith<OAuthExchangeRequest> get copyWith => _$OAuthExchangeRequestCopyWithImpl<OAuthExchangeRequest>(this as OAuthExchangeRequest, _$identity);

  /// Serializes this OAuthExchangeRequest to a JSON map.
  Map<String, dynamic> toJson();


@override
bool operator ==(Object other) {
  final _this = this as OAuthExchangeRequest;
  return identical(this, other) || (other.runtimeType == runtimeType&&other is OAuthExchangeRequest&&(identical(other.code, _this.code) || other.code == _this.code)&&(identical(other.codeVerifier, _this.codeVerifier) || other.codeVerifier == _this.codeVerifier));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode {
  final _this = this as OAuthExchangeRequest;
  return Object.hash(runtimeType,_this.code,_this.codeVerifier);
}

@override
String toString() {
  final _this = this as OAuthExchangeRequest;
  return 'OAuthExchangeRequest(code: ${_this.code}, codeVerifier: ${_this.codeVerifier})';
}


}

/// @nodoc
abstract mixin class $OAuthExchangeRequestCopyWith<$Res>  {
  factory $OAuthExchangeRequestCopyWith(OAuthExchangeRequest value, $Res Function(OAuthExchangeRequest) _then) = _$OAuthExchangeRequestCopyWithImpl;
@useResult
$Res call({
 String code,@JsonKey(name: 'code_verifier') String? codeVerifier
});




}
/// @nodoc
class _$OAuthExchangeRequestCopyWithImpl<$Res>
    implements $OAuthExchangeRequestCopyWith<$Res> {
  _$OAuthExchangeRequestCopyWithImpl(this._self, this._then);

  final OAuthExchangeRequest _self;
  final $Res Function(OAuthExchangeRequest) _then;

/// Create a copy of OAuthExchangeRequest
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? code = null,Object? codeVerifier = freezed,}) {
  return _then(OAuthExchangeRequest(
code: null == code ? _self.code : code // ignore: cast_nullable_to_non_nullable
as String,codeVerifier: freezed == codeVerifier ? _self.codeVerifier : codeVerifier // ignore: cast_nullable_to_non_nullable
as String?,
  ));
}

}


/// Adds pattern-matching-related methods to [OAuthExchangeRequest].
extension OAuthExchangeRequestPatterns on OAuthExchangeRequest {
/// A variant of `map` that fallback to returning `orElse`.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case _:
///     return orElse();
/// }
/// ```

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _OAuthExchangeRequest value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _OAuthExchangeRequest() when $default != null:
return $default(_that);case _:
  return orElse();

}
}
/// A `switch`-like method, using callbacks.
///
/// Callbacks receives the raw object, upcasted.
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case final Subclass2 value:
///     return ...;
/// }
/// ```

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _OAuthExchangeRequest value)  $default,){
final _that = this;
switch (_that) {
case _OAuthExchangeRequest():
return $default(_that);case _:
  throw StateError('Unexpected subclass');

}
}
/// A variant of `map` that fallback to returning `null`.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case _:
///     return null;
/// }
/// ```

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _OAuthExchangeRequest value)?  $default,){
final _that = this;
switch (_that) {
case _OAuthExchangeRequest() when $default != null:
return $default(_that);case _:
  return null;

}
}
/// A variant of `when` that fallback to an `orElse` callback.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case _:
///     return orElse();
/// }
/// ```

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( String code, @JsonKey(name: 'code_verifier')  String? codeVerifier)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _OAuthExchangeRequest() when $default != null:
return $default(_that.code,_that.codeVerifier);case _:
  return orElse();

}
}
/// A `switch`-like method, using callbacks.
///
/// As opposed to `map`, this offers destructuring.
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case Subclass2(:final field2):
///     return ...;
/// }
/// ```

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( String code, @JsonKey(name: 'code_verifier')  String? codeVerifier)  $default,) {final _that = this;
switch (_that) {
case _OAuthExchangeRequest():
return $default(_that.code,_that.codeVerifier);case _:
  throw StateError('Unexpected subclass');

}
}
/// A variant of `when` that fallback to returning `null`
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case _:
///     return null;
/// }
/// ```

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( String code, @JsonKey(name: 'code_verifier')  String? codeVerifier)?  $default,) {final _that = this;
switch (_that) {
case _OAuthExchangeRequest() when $default != null:
return $default(_that.code,_that.codeVerifier);case _:
  return null;

}
}

}

/// @nodoc
@JsonSerializable()

class _OAuthExchangeRequest implements OAuthExchangeRequest {
  const _OAuthExchangeRequest({required this.code, @JsonKey(name: 'code_verifier') this.codeVerifier});
  factory _OAuthExchangeRequest.fromJson(Map<String, dynamic> json) => _$OAuthExchangeRequestFromJson(json);

@override final  String code;
@override@JsonKey(name: 'code_verifier') final  String? codeVerifier;

/// Create a copy of OAuthExchangeRequest
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$OAuthExchangeRequestCopyWith<_OAuthExchangeRequest> get copyWith => __$OAuthExchangeRequestCopyWithImpl<_OAuthExchangeRequest>(this, _$identity);

@override
Map<String, dynamic> toJson() {
  return _$OAuthExchangeRequestToJson(this, );
}

@override
bool operator ==(Object other) {
    return identical(this, other) || (other.runtimeType == runtimeType&&other is _OAuthExchangeRequest&&(identical(other.code, code) || other.code == code)&&(identical(other.codeVerifier, codeVerifier) || other.codeVerifier == codeVerifier));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode {
    return Object.hash(runtimeType,code,codeVerifier);
}

@override
String toString() {
    return 'OAuthExchangeRequest(code: $code, codeVerifier: $codeVerifier)';
}


}

/// @nodoc
abstract mixin class _$OAuthExchangeRequestCopyWith<$Res> implements $OAuthExchangeRequestCopyWith<$Res> {
  factory _$OAuthExchangeRequestCopyWith(_OAuthExchangeRequest value, $Res Function(_OAuthExchangeRequest) _then) = __$OAuthExchangeRequestCopyWithImpl;
@override @useResult
$Res call({
 String code,@JsonKey(name: 'code_verifier') String? codeVerifier
});




}
/// @nodoc
class __$OAuthExchangeRequestCopyWithImpl<$Res>
    implements _$OAuthExchangeRequestCopyWith<$Res> {
  __$OAuthExchangeRequestCopyWithImpl(this._self, this._then);

  final _OAuthExchangeRequest _self;
  final $Res Function(_OAuthExchangeRequest) _then;

/// Create a copy of OAuthExchangeRequest
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? code = null,Object? codeVerifier = freezed,}) {
  return _then(_OAuthExchangeRequest(
code: null == code ? _self.code : code // ignore: cast_nullable_to_non_nullable
as String,codeVerifier: freezed == codeVerifier ? _self.codeVerifier : codeVerifier // ignore: cast_nullable_to_non_nullable
as String?,
  ));
}


}

// dart format on
