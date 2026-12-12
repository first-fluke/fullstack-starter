// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint, type=warning, deprecated_member_use, deprecated_member_use_from_same_package
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'passkey_authentication_options_request.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// dart format off
T _$identity<T>(T value) => value;

/// @nodoc
mixin _$PasskeyAuthenticationOptionsRequest {

 String get email;
/// Create a copy of PasskeyAuthenticationOptionsRequest
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$PasskeyAuthenticationOptionsRequestCopyWith<PasskeyAuthenticationOptionsRequest> get copyWith => _$PasskeyAuthenticationOptionsRequestCopyWithImpl<PasskeyAuthenticationOptionsRequest>(this as PasskeyAuthenticationOptionsRequest, _$identity);

  /// Serializes this PasskeyAuthenticationOptionsRequest to a JSON map.
  Map<String, dynamic> toJson();


@override
bool operator ==(Object other) {
  final _this = this as PasskeyAuthenticationOptionsRequest;
  return identical(this, other) || (other.runtimeType == runtimeType&&other is PasskeyAuthenticationOptionsRequest&&(identical(other.email, _this.email) || other.email == _this.email));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode {
  final _this = this as PasskeyAuthenticationOptionsRequest;
  return Object.hash(runtimeType,_this.email);
}

@override
String toString() {
  final _this = this as PasskeyAuthenticationOptionsRequest;
  return 'PasskeyAuthenticationOptionsRequest(email: ${_this.email})';
}


}

/// @nodoc
abstract mixin class $PasskeyAuthenticationOptionsRequestCopyWith<$Res>  {
  factory $PasskeyAuthenticationOptionsRequestCopyWith(PasskeyAuthenticationOptionsRequest value, $Res Function(PasskeyAuthenticationOptionsRequest) _then) = _$PasskeyAuthenticationOptionsRequestCopyWithImpl;
@useResult
$Res call({
 String email
});




}
/// @nodoc
class _$PasskeyAuthenticationOptionsRequestCopyWithImpl<$Res>
    implements $PasskeyAuthenticationOptionsRequestCopyWith<$Res> {
  _$PasskeyAuthenticationOptionsRequestCopyWithImpl(this._self, this._then);

  final PasskeyAuthenticationOptionsRequest _self;
  final $Res Function(PasskeyAuthenticationOptionsRequest) _then;

/// Create a copy of PasskeyAuthenticationOptionsRequest
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? email = null,}) {
  return _then(PasskeyAuthenticationOptionsRequest(
email: null == email ? _self.email : email // ignore: cast_nullable_to_non_nullable
as String,
  ));
}

}


/// Adds pattern-matching-related methods to [PasskeyAuthenticationOptionsRequest].
extension PasskeyAuthenticationOptionsRequestPatterns on PasskeyAuthenticationOptionsRequest {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _PasskeyAuthenticationOptionsRequest value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _PasskeyAuthenticationOptionsRequest() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _PasskeyAuthenticationOptionsRequest value)  $default,){
final _that = this;
switch (_that) {
case _PasskeyAuthenticationOptionsRequest():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _PasskeyAuthenticationOptionsRequest value)?  $default,){
final _that = this;
switch (_that) {
case _PasskeyAuthenticationOptionsRequest() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( String email)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _PasskeyAuthenticationOptionsRequest() when $default != null:
return $default(_that.email);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( String email)  $default,) {final _that = this;
switch (_that) {
case _PasskeyAuthenticationOptionsRequest():
return $default(_that.email);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( String email)?  $default,) {final _that = this;
switch (_that) {
case _PasskeyAuthenticationOptionsRequest() when $default != null:
return $default(_that.email);case _:
  return null;

}
}

}

/// @nodoc
@JsonSerializable()

class _PasskeyAuthenticationOptionsRequest implements PasskeyAuthenticationOptionsRequest {
  const _PasskeyAuthenticationOptionsRequest({required this.email});
  factory _PasskeyAuthenticationOptionsRequest.fromJson(Map<String, dynamic> json) => _$PasskeyAuthenticationOptionsRequestFromJson(json);

@override final  String email;

/// Create a copy of PasskeyAuthenticationOptionsRequest
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$PasskeyAuthenticationOptionsRequestCopyWith<_PasskeyAuthenticationOptionsRequest> get copyWith => __$PasskeyAuthenticationOptionsRequestCopyWithImpl<_PasskeyAuthenticationOptionsRequest>(this, _$identity);

@override
Map<String, dynamic> toJson() {
  return _$PasskeyAuthenticationOptionsRequestToJson(this, );
}

@override
bool operator ==(Object other) {
    return identical(this, other) || (other.runtimeType == runtimeType&&other is _PasskeyAuthenticationOptionsRequest&&(identical(other.email, email) || other.email == email));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode {
    return Object.hash(runtimeType,email);
}

@override
String toString() {
    return 'PasskeyAuthenticationOptionsRequest(email: $email)';
}


}

/// @nodoc
abstract mixin class _$PasskeyAuthenticationOptionsRequestCopyWith<$Res> implements $PasskeyAuthenticationOptionsRequestCopyWith<$Res> {
  factory _$PasskeyAuthenticationOptionsRequestCopyWith(_PasskeyAuthenticationOptionsRequest value, $Res Function(_PasskeyAuthenticationOptionsRequest) _then) = __$PasskeyAuthenticationOptionsRequestCopyWithImpl;
@override @useResult
$Res call({
 String email
});




}
/// @nodoc
class __$PasskeyAuthenticationOptionsRequestCopyWithImpl<$Res>
    implements _$PasskeyAuthenticationOptionsRequestCopyWith<$Res> {
  __$PasskeyAuthenticationOptionsRequestCopyWithImpl(this._self, this._then);

  final _PasskeyAuthenticationOptionsRequest _self;
  final $Res Function(_PasskeyAuthenticationOptionsRequest) _then;

/// Create a copy of PasskeyAuthenticationOptionsRequest
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? email = null,}) {
  return _then(_PasskeyAuthenticationOptionsRequest(
email: null == email ? _self.email : email // ignore: cast_nullable_to_non_nullable
as String,
  ));
}


}

// dart format on
