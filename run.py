import os
import secrets
import uvicorn
if __name__ == '__main__':
    os.environ.setdefault('ROBOLAB_TEACHER_KEY',secrets.token_urlsafe(12))
    print('RoboLab: http://127.0.0.1:8000',flush=True)
    print('Administrator registration key (local administrator only): '+os.environ['ROBOLAB_TEACHER_KEY'],flush=True)
    uvicorn.run('app.main:api',host='127.0.0.1',port=8000)
