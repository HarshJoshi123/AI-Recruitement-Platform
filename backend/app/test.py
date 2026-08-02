from database import engine


try:
    with engine.connect() as conn:
        print("Success")
except Exception as e:
    print("error",e)