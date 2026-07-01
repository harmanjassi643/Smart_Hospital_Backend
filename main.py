# import fastapi
from fastapi import FastAPI

# import depends
from fastapi import Depends

# import Httpexception
from fastapi import HTTPException

# import database session
from sqlalchemy.orm import Session

# import password hashing
from passlib.context import CryptContext

# import jwt 
from jose import jwt

# import datetime
from datetime import datetime, timedelta

# import database connection
from database import engine

# import base
from database import Base

# import dependency
from database import get_db

# import model
from models import Patient

# import schemas
from schemas import RegisterSchema
from schemas import LoginSchema

from fastapi.middleware.cors import CORSMiddleware

# createFastapi application
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# create database tables
Base.metadata.create_all(bind = engine)

# create password hashing object
pwd_context = CryptContext(schemes=["bcrypt"] , deprecated = "auto")

# secret key
SECRET_KEY = "Hospital_secret_key"

# algorithm
ALGORITHM = "HS256"

# token expiry time
ACCESS_TOKEN_EXPIRE_MINUTES = 30
# the JWT access token will remain valid for 30 minutes after it is generated

from datetime import datetime,timedelta,timezone
# import the tools needed to work with the current date,time,time difference and the UTC timezone

# create a function to generate a jwt access token:
def create_access_token(data:dict):

    # make a copy of the user data(payload)
    # create a copy so we can safely add the expiry time without changing the orignal data
    to_encode = data.copy()

    # calculate the token expiry time
    # current UTC time + token expiry duration (e.g , 30 minutes)
    expire = datetime.now(timezone.utc) + timedelta(minutes= ACCESS_TOKEN_EXPIRE_MINUTES)

    # add the expiry time to the payload
    # after this time , the token will no longer be valid
    to_encode.update({"exp":expire})

    # generate the jwt token
    # the payload is digitally signed using the secret key and algorithm
    token = jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)


    # return the genrated JWT token to the user
    # this token will be used to access protected APIs
    return token

# create endpoint for patient registration
@app.post("/register")

# create function
def register_user(user:RegisterSchema, db: Session = Depends(get_db)):

    # verify user
    existing_user = db.query(Patient).filter(Patient.username == user.username).first()

    # check user
    if existing_user:
        raise HTTPException(status_code=400, detail="Username Already Exists")
    
    # hash password
    hashed_password = pwd_context.hash(user.password)

    # create patient object
    new_user = Patient(
        username = user.username,
        password = hashed_password,
        role = user.role,
        patient_name = user.patient_name,
        age = user.age,
        gender = user.gender,
        blood_group = user.blood_group,
        mobile = user.mobile,
        email = user.email)
    
    # add user 
    db.add(new_user)

    # commit changes
    db.commit()

    # refresh object
    db.refresh(new_user)

    # return response
    return{"Message":"Patient Registerd Successfully"}

# create endpoint for patient login
@app.post("/login")

# create function
def login_user(user:LoginSchema,db: Session = Depends(get_db)):

    # verify username
    existing_user = db.query(Patient).filter(Patient.username == user.username).first()

    # check username
    if not existing_user:

        # raise exception
        raise HTTPException(status_code=404,detail="User not found")
    
    # verify password
    if not pwd_context.verify(user.password, existing_user.password):

        # raise exception
        raise HTTPException(status_code=401 , detail= "Invalid Password")
    
    # create payload
    payload = {"sub" : existing_user.username, "role": existing_user.role}
    # create the payload containing the user's username and role this information will be stored inside theJWT token

    # generate token
    access_token = create_access_token(payload)

    # generate token
    access_token = create_access_token(payload)

    # return the generated JWT token and specify that the use this token is the Authorization header with the bearer prefix
    return{"Access_token":access_token, "token_type":"Bearer"}

# the api verifies the user's login creadentiaal , create a jwt token containing the user's details , and returns the tokens
# for accessing protected api's which we will create later

# as per day2
# import jwt error , which is used to catch invalid JWT token(wrong, expired ,modified)
from jose import JWTError

# import bearer authentication , reads the authorization header(Authorization : Bearer eyJhbGc...)
from fastapi.security import HTTPBearer

# import authorization credentials, stores the token sent by the user
from fastapi.security import HTTPAuthorizationCredentials

# create bearer object, as it automatically extrats (Bearer eyJhbGc... )
security = HTTPBearer()


# function to verify the JWT Token received in the authorization header
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
# Depends(Security) , automaticcally extracts the token from the request header , while
# credentials stores the authorization header containing the Bearer token

    try: 
    # try to validate the token

        token=credentials.credentials
        # extract only the JWT token from the Authorization header , e.g , "Bearer  <tokens>" -> "<token>"

        # decode token
        payload = jwt.decode(token, SECRET_KEY, algorithms = [ALGORITHM])
        # verify the token using the secret key and algorithm, if valid, extract the user information(payload)

        return payload
        # return the decoded user information stored inside the token

    except JWTError:
    # execute if the token is invalid , expired or has been modified

        raise HTTPException(status_code=401 , detail="Invalid Token")
        # return an unauthorized access token
    
# this function extrats the JWT Token form the Authorization header , verifies it and returns the user information if the token is valid

# create a protected endpoint
@app.get("/protected")

def protected_route(payload:dict = Depends(verify_token)):
# it allow access only after the JWT token is successfully verified and payload contains the user
# information extracted from the token

    return {"Message": "Access granted", "payload":payload}

# now, go to postman and verify it where it means your jwt token is valid , the user vivek123 is authenticated ,
# has the role Patient , and the token will expire at the specified time(exp).


# # create endpoint for patient profile 
@app.get("/profile")

# create function
def get_profile(payload : dict = Depends(verify_token), db:Session = Depends(get_db)):

    # extract ther username stored inside the JWT
    username = payload["sub"]

    # verify user, find the logged-in user's record
    existing_user= db.query(Patient).filter(Patient.username == username).first()

    # check user
    if not existing_user:

        # raise exception
        raise HTTPException(status_code=404,detail="User Not Found")
    
    # return response , user details
    return{
        "id": existing_user.id,

        "username":existing_user.username,

        "role": existing_user.role,

        "patient_name":existing_user.patient_name,

        "age": existing_user.age,

        "gender": existing_user.gender,

        "blood_group":existing_user.blood_group,

        "mobile":existing_user.mobile,

        "email":existing_user.email
    }

# /protected only verifies the JWT token, whereas /profile also need to query the database,
# so it requires db:Session = Depends(get_db)

from schemas import UpdateProfileSchema

# create endpoint for updating profile
@app.put("/update_profile")

# create function
def update_profile(updated_user : UpdateProfileSchema,payload: dict = Depends(verify_token), db:Session = Depends(get_db)):

    # extract the username stored inside the JWT
    username = payload["sub"]

    # verify user , find the logged -in user's record
    existing_user = db.query(Patient).filter(Patient.username == username).first()

    # check user
    if not existing_user:

        # raise exception
        raise HTTPException(status_code=404, detail = "User not Found")
    
    # update patient name
    existing_user.patient_name = updated_user.patient_name

    # update age
    existing_user.age = updated_user.age

    # update gender 
    existing_user.gender = updated_user.gender

    # update blood group
    existing_user.blood_group = updated_user.blood_group

    # update mobile
    existing_user.mobile = updated_user.mobile

    # updated email
    existing_user.email = updated_user.email

    # commit changes
    db.commit()

    # refresh object
    db.refresh(existing_user)

    # return response
    return{"Message":"Profile Updated Successfully"}


# as per day 3
# uploadinng file

# import upload file

from fastapi import UploadFile
# import file
from fastapi import File

# import os
import os

os.makedirs("uploads",exist_ok=True)
# create the uploads folder if it doesn't exits and do nothing if the folder already exists


# create a endpoint for uploading medical report
@app.post("/upload_report")
def upload_report(file:UploadFile=File(...),payload:dict=Depends(verify_token)):
    # here UploadFile specifies,what kind of data am i  expecting (ans is a file ,and  it can be of anytype)
    # file(...) specifies,is this file required (ans is yes ,make it madnotaory)
    # verify_token () checks the user 's JWT token before allowing to upload the file

    file_path=f"uploads/{file.filename}"
    # create the location where you want to save the uploaded file
    # now suppose the uploaded file is blood_report.pdf then file_path becomes uploads/blood_report.pdf

    with open(file_path,"wb")as saved_file:
        # when the user uploads a file it is in FastAPI's memory (RAM)
        # it create a new blank file, copies the uploaded file data from Fastapi memory into it
        # and saves it permanently in the uploads folder

          saved_file.write(file.file.read())

        # extract username
    username=payload["sub"]


        #  returns a success mesage and the uploaded file name
    return{"message":"medical report uploaded successfully","filename":file.filename,"uploaded_by":username}  