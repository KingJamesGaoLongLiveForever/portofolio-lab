import bcrypt

from portfoliolab.repositories import portfolio_repository


def get_user_by_id(db_path, user_id):
    return portfolio_repository.get_user_by_id(db_path, user_id)


def get_user_by_username(db_path, username):
    return portfolio_repository.get_user_by_username(db_path, username)


def get_user_by_email(db_path, email):
    return portfolio_repository.get_user_by_email(db_path, email)


def create_user(db_path, username, email, password):
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    return portfolio_repository.insert_user_with_starter_data(
        db_path=db_path,
        username=username,
        email=email,
        password_hash=password_hash,
    )


def check_password(stored_hash, password):
    return bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8"))


def set_user_password(db_path, user_id, new_password: str):
    if not new_password or len(new_password) < 8:
        raise ValueError("Password must be at least 8 characters")
    password_hash = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    portfolio_repository.update_user_password_hash(db_path, user_id, password_hash)
