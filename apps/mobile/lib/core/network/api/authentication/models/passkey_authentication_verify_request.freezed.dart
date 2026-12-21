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


/// Create a copy of PasskeyAuthenticationVerifyRequest
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$PasskeyAuthenticationVerifyRequestCopyWith<PasskeyAuthenticationVerifyRequest> get copyWith => _$PasskeyAuthenticationVerifyRequestCopyWithImpl<PasskeyAuthenticationVerifyRequest>(this as PasskeyAuthenticationVerifyRequest, _$identity);



@override
bool operator ==(Object other) {
  final _this = this as PasskeyAuthenticationVerifyRequest;
  return identical(this, other) || (other.runtimeType == runtimeType&&other is PasskeyAuthenticationVerifyRequest&&(identical(other.ceremonyId, _this.ceremonyId) || other.ceremonyId == _this.ceremonyId)&&const DeepCollectionEquality().equals(other.credential, _this.credential)&&const DeepCollectionEquality().equals(other.additionalProperties, _this.additionalProperties));
}


@override
int get hashCode {
  final _this = this as PasskeyAuthenticationVerifyRequest;
  return Object.hash(runtimeType,_this.ceremonyId,const DeepCollectionEquality().hash(_this.credential),const DeepCollectionEquality().hash(_this.additionalProperties));
}

@override
String toString() {
  final _this = this as PasskeyAuthenticationVerifyRequest;
  return 'PasskeyAuthenticationVerifyRequest(ceremonyId: ${_this.ceremonyId}, credential: ${_this.credential}, additionalProperties: ${_this.additionalProperties})';
}


}

/// @nodoc
abstract mixin class $PasskeyAuthenticationVerifyRequestCopyWith<$Res>  {
  factory $PasskeyAuthenticationVerifyRequestCopyWith(PasskeyAuthenticationVerifyRequest value, $Res Function(PasskeyAuthenticationVerifyRequest) _then) = _$PasskeyAuthenticationVerifyRequestCopyWithImpl;
@useResult
$Res call({
@JsonKey(name: 'ceremony_id', required: true, disallowNullValue: true) String ceremonyId,@JsonKey(required: true, disallowNullValue: true) Map<String, Object?> credential,@JsonKey(readValue: PasskeyAuthenticationVerifyRequest._extras, fromJson: PasskeyAuthenticationVerifyRequest._readExtras, includeToJson: false) Map<String, Object?> additionalProperties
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
@pragma('vm:prefer-inline') @override $Res call({Object? ceremonyId = null,Object? credential = null,Object? additionalProperties = null,}) {
  return _then(PasskeyAuthenticationVerifyRequest(
ceremonyId: null == ceremonyId ? _self.ceremonyId : ceremonyId // ignore: cast_nullable_to_non_nullable
as String,credential: null == credential ? _self.credential : credential // ignore: cast_nullable_to_non_nullable
as Map<String, Object?>,additionalProperties: null == additionalProperties ? _self.additionalProperties : additionalProperties // ignore: cast_nullable_to_non_nullable
as Map<String, Object?>,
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>({required TResult orElse(),}){
final _that = this;
switch (_that) {
case _:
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

@optionalTypeArgs TResult map<TResult extends Object?>(){
final _that = this;
switch (_that) {
case _:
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(){
final _that = this;
switch (_that) {
case _:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>({required TResult orElse(),}) {final _that = this;
switch (_that) {
case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>() {final _that = this;
switch (_that) {
case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>() {final _that = this;
switch (_that) {
case _:
  return null;

}
}

}

// dart format on
