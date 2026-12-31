# 예외처리기 모음. @app을 사용하지 않고 몰아넣고 메인파일로 보냄

'''
def login_required_error_handler(request:Request, ex:LoginRequiredError):
    print("LoginRequiredError exception_handler")
    return RedirectResponse("/user/login", status_code=status.HTTP_303_SEE_OTHER)

def login_required_error_handler2(request:Request, ex:LoginRequiredError):
    print("LoginRequiredError exception_handler")
    return RedirectResponse("/user/login", status_code=status.HTTP_303_SEE_OTHER)

def custom_error_handler(request:Request, ex:CustomError):
    print("LoginRequiredError exception_handler")
    return RedirectResponse("/user/login", status_code=status.HTTP_303_SEE_OTHER)

def register_exception_handler(app:FastAPI):
    app.add_exeption_handler(어떤Error, 어떤함수)
    app.add_exeption_handler(Error1, Error1Handler)
    app.add_exeption_handler(Error2, Error2Handler)
    app.add_exeption_handler(Error3, Error3Handler)
'''