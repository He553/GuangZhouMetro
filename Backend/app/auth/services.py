from ..models.user import User


def authenticate_user(username, password, session):
    """
    处理用户认证逻辑
    :param username: 用户名
    :param password: 密码
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, user: User or None)
    """
    try:
        user = session.query(User).filter(User.usr == username).first()
        if not user:
            return False, "User not found", None

        if user.pwd != password:
            return False, "Incorrect password", None

        return True, "Login successful", user
    except Exception as e:
        session.rollback()
        raise  # 重新抛出异常，由路由层处理

