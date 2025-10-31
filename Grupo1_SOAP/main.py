from fastapi import FastAPI, Request, Response
from spyne import Application, rpc, ServiceBase, Integer, Unicode, Boolean, Array
from spyne.protocol.soap import Soap11
from spyne.model.complex import ComplexModel
from spyne.server.wsgi import WsgiApplication
import json
from pathlib import Path
from pydantic import BaseModel

# Modelo Pydantic para la base de datos
class UsuarioDB(BaseModel):
    id: int
    nombre: str
    email: str
    edad: int

# Modelo Spyne para SOAP
class Usuario(ComplexModel):
    __namespace__ = "http://localhost:8000/soap"
    id = Integer
    nombre = Unicode
    email = Unicode
    edad = Integer

DATA_FILE = "usuario.json"

def init_db():
    if not Path(DATA_FILE).exists():
        with open(DATA_FILE, 'w') as file:
            json.dump([], file)

def read_users():
    with open(DATA_FILE, 'r') as file:
        data = json.load(file)
        return [UsuarioDB(**usuario) for usuario in data]

def write_users(usuarios):
    with open(DATA_FILE, 'w') as file:
        json.dump([usuario.dict() for usuario in usuarios], file, indent=2)

# Servicio SOAP con Spyne
class UsuarioService(ServiceBase):
    __namespace__ = "http://localhost:8000/soap"
    
    @rpc(_returns=Array(Usuario))
    def ObtenerUsuario(ctx):
        """Obtiene todos los usuarios"""
        usuarios_db = read_users()
        usuarios_soap = []
        for u in usuarios_db:
            usuario = Usuario()
            usuario.id = u.id
            usuario.nombre = u.nombre
            usuario.email = u.email
            usuario.edad = u.edad
            usuarios_soap.append(usuario)
        return usuarios_soap
    
    @rpc(Unicode, Unicode, Integer, _returns=Usuario)
    def CrearUsuario(ctx, nombre, email, edad):
        """Crea un nuevo usuario"""
        usuarios = read_users()
        nueva_id = max([u.id for u in usuarios], default=0) + 1
        
        nuevo_usuario = UsuarioDB(
            id=nueva_id,
            nombre=nombre,
            email=email,
            edad=edad
        )
        usuarios.append(nuevo_usuario)
        write_users(usuarios)
        
        # Retornar objeto Spyne
        usuario_response = Usuario()
        usuario_response.id = nuevo_usuario.id
        usuario_response.nombre = nuevo_usuario.nombre
        usuario_response.email = nuevo_usuario.email
        usuario_response.edad = nuevo_usuario.edad
        
        return usuario_response
    
    @rpc(Integer, _returns=Boolean)
    def BorrarUsuario(ctx, id):
        """Borra un usuario por ID"""
        usuarios = read_users()
        usuarios_filtrados = [u for u in usuarios if u.id != id]
        
        if len(usuarios) == len(usuarios_filtrados):
            return False
        
        write_users(usuarios_filtrados)
        return True

    @rpc(Integer, _returns=Usuario)
    def ObtenerUsuarioPorId(ctx, id):
        """Obtiene un usuario por su ID"""
        usuarios = read_users()
        for u in usuarios:
            if u.id == id:
                usuario = Usuario()
                usuario.id = u.id
                usuario.nombre = u.nombre
                usuario.email = u.email
                usuario.edad = u.edad
                return usuario
        # Si no se encuentra
        return None

    @rpc(Integer, Unicode, Unicode, Integer, _returns=Boolean)
    def ActualizarUsuario(ctx, id, nombre, email, edad):
        """Actualiza un usuario existente"""
        usuarios = read_users()
        actualizado = False

        for i, u in enumerate(usuarios):
            if u.id == id:
                usuarios[i] = UsuarioDB(id=id, nombre=nombre, email=email, edad=edad)
                actualizado = True
                break

        if actualizado:
            write_users(usuarios)
        return actualizado

# Crear aplicación Spyne
soap_app = Application(
    [UsuarioService],
    tns='http://localhost:8000/soap',
    in_protocol=Soap11(validator='lxml'),
    out_protocol=Soap11()
)

# Crear WSGI app de Spyne
wsgi_app = WsgiApplication(soap_app)

# FastAPI app
app = FastAPI()

# Inicializar BD
init_db()

@app.post("/soap")
@app.get("/soap")
async def soap_endpoint(request: Request):
    """Endpoint SOAP que maneja las peticiones"""
    
    # Convertir Request de Starlette a environ WSGI
    environ = {
        'REQUEST_METHOD': request.method,
        'SCRIPT_NAME': '',
        'PATH_INFO': request.url.path,
        'QUERY_STRING': request.url.query or '',
        'CONTENT_TYPE': request.headers.get('content-type', ''),
        'CONTENT_LENGTH': request.headers.get('content-length', ''),
        'SERVER_NAME': request.url.hostname,
        'SERVER_PORT': str(request.url.port),
        'SERVER_PROTOCOL': 'HTTP/1.1',
        'wsgi.version': (1, 0),
        'wsgi.url_scheme': request.url.scheme,
        'wsgi.input': None,
        'wsgi.errors': None,
        'wsgi.multithread': False,
        'wsgi.multiprocess': True,
        'wsgi.run_once': False,
    }
    
    # Agregar headers HTTP
    for key, value in request.headers.items():
        key = key.upper().replace('-', '_')
        if key not in ('CONTENT_TYPE', 'CONTENT_LENGTH'):
            environ[f'HTTP_{key}'] = value
    
    # Leer el body
    body = await request.body()
    
    from io import BytesIO
    environ['wsgi.input'] = BytesIO(body)
    environ['CONTENT_LENGTH'] = str(len(body))
    
    # Capturar la respuesta
    response_data = []
    response_status = None
    response_headers = []
    
    def start_response(status, headers):
        nonlocal response_status, response_headers
        response_status = int(status.split()[0])
        response_headers = headers
    
    # Ejecutar la app WSGI
    app_iter = wsgi_app(environ, start_response)
    for data in app_iter:
        response_data.append(data)
    
    # Preparar headers
    headers_dict = {key: value for key, value in response_headers}
    
    return Response(
        content=b''.join(response_data),
        status_code=response_status,
        headers=headers_dict
    )

# @app.get("/soap?wsdl")
# @app.get("/soap/")
# async def wsdl_endpoint():
#     """Endpoint para servir el WSDL"""
#     wsdl_content = soap_app.get_service_class().get_service_names()[0]
    
#     # Leer el archivo WSDL
#     try:
#         with open('usuarios.wsdl', 'r', encoding='utf-8') as f:
#             wsdl = f.read()
#         from starlette.responses import Response
#         return Response(content=wsdl, media_type="text/xml")
#     except FileNotFoundError:
#         return {"error": "WSDL file not found"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)