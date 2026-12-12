// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint, type=warning, deprecated_member_use, deprecated_member_use_from_same_package
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'passkey_authentication_verify_request.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// dart format off
T _$identity<T>(T value) => value;

/// @nodoc
mixin _$PasskeyAuthenticationVerifyRequest {

@JsonKey(name: 'ceremony_id') String get ceremonyId; Map<String, dynamic> get credential;
/// Create a copy of PasskeyAuthenticationVerifyRequest
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$PasskeyAuthenticationVerifyRequestCopyWith<PasskeyAuthenticationVerifyRequest> get copyWith => _$PasskeyAuthenticationVerifyRequestCopyWithImpl<PasskeyAuthenticationVerifyRequest>(this as PasskeyAuthenticationVerifyRequest, _$identity);

  /// Serializes this PasskeyAuthenticationVerifyRequest to a JSON map.
  Map<String, dynamic> toJson();


@override
bool operator ==(Object other) {
  final _this = this as PasskeyAuthenticationVerifyRequest;
  return identical(this, other) || (other.runtimeType == runtimeType&&other is PasskeyAuthenticationVerifyRequest&&(identical(other.ceremonyId, _this.ceremonyId) || other.ceremonyId == _this.ceremonyId)&&const DeepCollectionEquality().equals(other.credential, _this.credential));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode {
  final _this = this as PasskeyAuthenticationVerifyRequest;
  return Object.hash(runtimeType,_this.ceremonyId,const DeepCollectionEquality().hash(_this.credential));
}

@override
String toString() {
  final _this = this as PasskeyAuthenticationVerifyRequest;
  return 'PasskeyAuthenticationVerifyRequest(ceremonyId: ${_this.ceremonyId}, credential: ${_this.credential})';
}


}

/// @nodoc
abstract mixin class $PasskeyAuthenticationVerifyRequestCopyWith<$Res>  {
  factory $PasskeyAuthenticationVerifyRequestCopyWith(PasskeyAuthenticationVerifyRequest value, $Res Function(PasskeyAuthenticationVerifyRequest) _then) = _$PasskeyAuthenticationVerifyRequestCopyWithImpl;
@useResult
$Res call({
@JsonKey(name: 'ceremony_id') String ceremonyId, Map<String, dynamic> credential
});




}
/// @nodoc
class _$PasskeyAuthenticationVerifyRequestCopyWithImpl<$Res>
    implements $PasskeyAuthenticationVerifyRequestCopyWith<$Res> {
  _$PasskeyAuthenticationVerifyRequestCopyWithImpl(this._self, this._then);

  final PasskeyAuthenticationVerifyRequest _self;
  final $Res Function(PasskeyAuthenticationVerifyRequest) _then;

/// Create a copy of PasskeyAuthenticationVerifyRequest
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? ceremonyId = null,Object? credential = null,}) {
  return _then(PasskeyAuthenticationVerifyRequest(
ceremonyId: null == ceremonyId ? _self.ceremonyId : ceremonyId // ignore: cast_nullable_to_non_nullable
as String,credential: null == credential ? _self.credential : credential // ignore: cast_nullable_to_non_nullable
as Map<String, dynamic>,
  ));
}

}


/// Adds pattern-matching-related methods to [PasskeyAuthenticationVerifyRequest].
extension PasskeyAuthenticationVerifyRequestPatterns on PasskeyAuthenticationVerifyRequest {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _PasskeyAuthenticationVerifyRequest value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _PasskeyAuthenticationVerifyRequest() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _PasskeyAuthenticationVerifyRequest value)  $default,){
final _that = this;
switch (_that) {
case _PasskeyAuthenticationVerifyRequest():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _PasskeyAuthenticationVerifyRequest value)?  $default,){
final _that = this;
switch (_that) {
case _PasskeyAuthenticationVerifyRequest() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function(@JsonKey(name: 'ceremony_id')  String ceremonyId,  Map<String, dynamic> credential)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _PasskeyAuthenticationVerifyRequest() when $default != null:
return $default(_that.ceremonyId,_that.credential);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function(@JsonKey(name: 'ceremony_id')  String ceremonyId,  Map<String, dynamic> credential)  $default,) {final _that = this;
switch (_that) {
case _PasskeyAuthenticationVerifyRequest():
return $default(_that.ceremonyId,_that.credential);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function(@JsonKey(name: 'ceremony_id')  String ceremonyId,  Map<String, dynamic> credential)?  $default,) {final _that = this;
switch (_that) {
case _PasskeyAuthenticationVerifyRequest() when $default != null:
return $default(_that.ceremonyId,_that.credential);case _:
  return null;

}
}

}

/// @nodoc
@JsonSerializable()

class _PasskeyAuthenticationVerifyRequest implements PasskeyAuthenticationVerifyRequest {
  const _PasskeyAuthenticationVerifyRequest({@JsonKey(name: 'ceremony_id') required this.ceremonyId, required  Map<String, dynamic> credential}): _credential = credential;
  factory _PasskeyAuthenticationVerifyRequest.fromJson(Map<String, dynamic> json) => _$PasskeyAuthenticationVerifyRequestFromJson(json);

@override@JsonKey(name: 'ceremony_id') final  String ceremonyId;
 final  Map<String, dynamic> _credential;
@override Map<String, dynamic> get credential {
  if (_credential is EqualUnmodifiableMapView) return _credential;
  // ignore: implicit_dynamic_type
  return EqualUnmodifiableMapView(_credential);
}


/// Create a copy of PasskeyAuthenticationVerifyRequest
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$PasskeyAuthenticationVerifyRequestCopyWith<_PasskeyAuthenticationVerifyRequest> get copyWith => __$PasskeyAuthenticationVerifyRequestCopyWithImpl<_PasskeyAuthenticationVerifyRequest>(this, _$identity);

@override
Map<String, dynamic> toJson() {
  return _$PasskeyAuthenticationVerifyRequestToJson(this, );
}

@override
bool operator ==(Object other) {
    return identical(this, other) || (other.runtimeType == runtimeType&&other is _PasskeyAuthenticationVerifyRequest&&(identical(other.ceremonyId, ceremonyId) || other.ceremonyId == ceremonyId)&&const DeepCollectionEquality().equals(other.credential, _credential));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode {
    return Object.hash(runtimeType,ceremonyId,const DeepCollectionEquality().hash(_credential));
}

@override
String toString() {
    return 'PasskeyAuthenticationVerifyRequest(ceremonyId: $ceremonyId, credential: $credential)';
}


}

/// @nodoc
abstract mixin class _$PasskeyAuthenticationVerifyRequestCopyWith<$Res> implements $PasskeyAuthenticationVerifyRequestCopyWith<$Res> {
  factory _$PasskeyAuthenticationVerifyRequestCopyWith(_PasskeyAuthenticationVerifyRequest value, $Res Function(_PasskeyAuthenticationVerifyRequest) _then) = __$PasskeyAuthenticationVerifyRequestCopyWithImpl;
@override @useResult
$Res call({
@JsonKey(name: 'ceremony_id') String ceremonyId, Map<String, dynamic> credential
});




}
/// @nodoc
class __$PasskeyAuthenticationVerifyRequestCopyWithImpl<$Res>
    implements _$PasskeyAuthenticationVerifyRequestCopyWith<$Res> {
  __$PasskeyAuthenticationVerifyRequestCopyWithImpl(this._self, this._then);

  final _PasskeyAuthenticationVerifyRequest _self;
  final $Res Function(_PasskeyAuthenticationVerifyRequest) _then;

/// Create a copy of PasskeyAuthenticationVerifyRequest
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? ceremonyId = null,Object? credential = null,}) {
  return _then(_PasskeyAuthenticationVerifyRequest(
ceremonyId: null == ceremonyId ? _self.ceremonyId : ceremonyId // ignore: cast_nullable_to_non_nullable
as String,credential: null == credential ? _self._credential : credential // ignore: cast_nullable_to_non_nullable
as Map<String, dynamic>,
  ));
}


}

// dart format on
