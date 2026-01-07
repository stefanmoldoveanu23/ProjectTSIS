from models import user_models
from models.user_models import UserType

class ManagerEntry(user_models.UserEntry):
    pass

class NewManager(user_models.NewUser):
    def into_entry(self) -> ManagerEntry:
        user_entry = super().into_entry()

        return ManagerEntry(
            name=self.name,
            email=str(self.email),
            password=user_entry.password,
            user_type=UserType.MANAGER,
            email_code=user_entry.email_code,
        )

class ManagerUpdate(user_models.UserUpdate):
    pass

class Manager(user_models.User):
    @staticmethod
    def class_user_type() -> UserType:
        return UserType.MANAGER