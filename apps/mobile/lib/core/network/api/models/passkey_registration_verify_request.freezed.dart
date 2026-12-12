// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint, type=warning, deprecated_member_use, deprecated_member_use_from_same_package
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'passkey_registration_verify_request.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// dart format off
T _$identity<T>(T value) => value;

/// @nodoc
mixin _$PasskeyRegistrationVerifyRequest {

@JsonKey(name: 'ceremony_id') String get ceremonyId; Map<String, dynamic> get credential;
/// Create a copy of PasskeyRegistrationVerifyRequest
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$PasskeyRegistrationVerifyRequestCopyWith<PasskeyRegistrationVerifyRequest> get copyWith => _$PasskeyRegistrationVerifyRequestCopyWithImpl<PasskeyRegistrationVerifyRequest>(this as PasskeyRegistrationVerifyRequest, _$identity);

  /// Serializes this PasskeyRegistrationVerifyRequest to a JSON map.
  Map<String, dynamic> toJson();


@override
bool operator ==(Object other) {
  final _this = this as PasskeyRegistrationVerifyRequest;
  return identical(this, other) || (other.runtimeType == runtimeType&&other is PasskeyRegistrationVerifyRequest&&(identical(other.ceremonyId, _this.ceremonyId) || other.ceremonyId == _this.ceremonyId)&&const DeepCollectionEquality().equals(other.credential, _this.credential));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode {
  final _this = this as PasskeyRegistrationVerifyRequest;
  return Object.hash(runtimeType,_this.ceremonyId,const DeepCollectionEquality().hash(_this.credential));
}

@override
String toString() {
  final _this = this as PasskeyRegistrationVerifyRequest;
  return 'PasskeyRegistrationVerifyRequest(ceremonyId: ${_this.ceremonyId}, credential: ${_this.credential})';
}


}

/// @nodoc
abstract mixin class $PasskeyRegistrationVerifyRequestCopyWith<$Res>  {
  factory $PasskeyRegistrationVerifyRequestCopyWith(PasskeyRegistrationVerifyRequest value, $Res Function(PasskeyRegistrationVerifyRequest) _then) = _$PasskeyRegistrationVerifyRequestCopyWithImpl;
@useResult
$Res call({
@JsonKey(name: 'ceremony_id') String ceremonyId, Map<String, dynamic> credential
});




}
/// @nodoc
class _$PasskeyRegistrationVerifyRequestCopyWithImpl<$Res>
    implements $PasskeyRegistrationVerifyRequestCopyWith<$Res> {
  _$PasskeyRegistrationVerifyRequestCopyWithImpl(this._self, this._then);

  final PasskeyRegistrationVerifyRequest _self;
  final $Res Function(PasskeyRegistrationVerifyRequest) _then;

/// Create a copy of PasskeyRegistrationVerifyRequest
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? ceremonyId = null,Object? credential = null,}) {
  return _then(PasskeyRegistrationVerifyRequest(
ceremonyId: null == ceremonyId ? _self.ceremonyId : ceremonyId // ignore: cast_nullable_to_non_nullable
as String,credential: null == credential ? _self.credential : credential // ignore: cast_nullable_to_non_nullable
as Map<String, dynamic>,
  ));
}

}


/// Adds pattern-matching-related methods to [PasskeyRegistrationVerifyRequest].
extension PasskeyRegistrationVerifyRequestPatterns on PasskeyRegistrationVerifyRequest {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _PasskeyRegistrationVerifyRequest value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _PasskeyRegistrationVerifyRequest() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _PasskeyRegistrationVerifyRequest value)  $default,){
final _that = this;
switch (_that) {
case _PasskeyRegistrationVerifyRequest():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _PasskeyRegistrationVerifyRequest value)?  $default,){
final _that = this;
switch (_that) {
case _PasskeyRegistrationVerifyRequest() when $default != null:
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
case _PasskeyRegistrationVerifyRequest() when $default != null:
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
case _PasskeyRegistrationVerifyRequest():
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
case _PasskeyRegistrationVerifyRequest() when $default != null:
return $default(_that.ceremonyId,_that.credential);case _:
  return null;

}
}

}

/// @nodoc
@JsonSerializable()

class _PasskeyRegistrationVerifyRequest implements PasskeyRegistrationVerifyRequest {
  const _PasskeyRegistrationVerifyRequest({@JsonKey(name: 'ceremony_id') required this.ceremonyId, required  Map<String, dynamic> credential}): _credential = credential;
  factory _PasskeyRegistrationVerifyRequest.fromJson(Map<String, dynamic> json) => _$PasskeyRegistrationVerifyRequestFromJson(json);

@override@JsonKey(name: 'ceremony_id') final  String ceremonyId;
 final  Map<String, dynamic> _credential;
@override Map<String, dynamic> get credential {
  if (_credential is EqualUnmodifiableMapView) return _credential;
  // ignore: implicit_dynamic_type
  return EqualUnmodifiableMapView(_credential);
}


/// Create a copy of PasskeyRegistrationVerifyRequest
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$PasskeyRegistrationVerifyRequestCopyWith<_PasskeyRegistrationVerifyRequest> get copyWith => __$PasskeyRegistrationVerifyRequestCopyWithImpl<_PasskeyRegistrationVerifyRequest>(this, _$identity);

@override
Map<String, dynamic> toJson() {
  return _$PasskeyRegistrationVerifyRequestToJson(this, );
}

@override
bool operator ==(Object other) {
    return identical(this, other) || (other.runtimeType == runtimeType&&other is _PasskeyRegistrationVerifyRequest&&(identical(other.ceremonyId, ceremonyId) || other.ceremonyId == ceremonyId)&&const DeepCollectionEquality().equals(other.credential, _credential));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode {
    return Object.hash(runtimeType,ceremonyId,const DeepCollectionEquality().hash(_credential));
}

@override
String toString() {
    return 'PasskeyRegistrationVerifyRequest(ceremonyId: $ceremonyId, credential: $credential)';
}


}

/// @nodoc
abstract mixin class _$PasskeyRegistrationVerifyRequestCopyWith<$Res> implements $PasskeyRegistrationVerifyRequestCopyWith<$Res> {
  factory _$PasskeyRegistrationVerifyRequestCopyWith(_PasskeyRegistrationVerifyRequest value, $Res Function(_PasskeyRegistrationVerifyRequest) _then) = __$PasskeyRegistrationVerifyRequestCopyWithImpl;
@override @useResult
$Res call({
@JsonKey(name: 'ceremony_id') String ceremonyId, Map<String, dynamic> credential
});




}
/// @nodoc
class __$PasskeyRegistrationVerifyRequestCopyWithImpl<$Res>
    implements _$PasskeyRegistrationVerifyRequestCopyWith<$Res> {
  __$PasskeyRegistrationVerifyRequestCopyWithImpl(this._self, this._then);

  final _PasskeyRegistrationVerifyRequest _self;
  final $Res Function(_PasskeyRegistrationVerifyRequest) _then;

/// Create a copy of PasskeyRegistrationVerifyRequest
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? ceremonyId = null,Object? credential = null,}) {
  return _then(_PasskeyRegistrationVerifyRequest(
ceremonyId: null == ceremonyId ? _self.ceremonyId : ceremonyId // ignore: cast_nullable_to_non_nullable
as String,credential: null == credential ? _self._credential : credential // ignore: cast_nullable_to_non_nullable
as Map<String, dynamic>,
  ));
}


}

// dart format on
