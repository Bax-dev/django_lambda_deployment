# accounts/authentication.py
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed
from bson import ObjectId
from .models import User


class MongoJWTAuthentication(JWTAuthentication):
    """
    Custom JWT authentication class that works with MongoDB ObjectId user IDs.
    """
    
    def get_user(self, validated_token):
        """
        Override to handle MongoDB ObjectId strings instead of integer IDs.
        """
        try:
            user_id = validated_token.get('user_id')
        except KeyError:
            raise InvalidToken('Token contained no recognizable user identification')

        if user_id is None:
            raise InvalidToken('Token contained no user identification')

        try:
            
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            user = User.objects.get(id=user_id)
        except (User.DoesNotExist, ValueError, TypeError) as e:
            raise AuthenticationFailed('User not found', code='user_not_found')
        except Exception as e:
            raise AuthenticationFailed('User lookup failed', code='user_lookup_failed')

        if not user.is_active:
            raise AuthenticationFailed('User is inactive', code='user_inactive')

        return user

