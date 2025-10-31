# SOAP - Grupo A

Para ejecutar este programa primero deben activar el entorno virtual, para eso ejecutaremos los siguientes comandos:
```bash
$ python -m venv .venv
$ . .\.venv\Scripts\activate.ps1 # Esto es para los que usan windows
$ source ./venv/bin/activate # Y esto para los que usan una terminal UNIX
```

ahora instalaremos los paquetes:
```bash
$ python -m pip install -r requirements.txt
```

Y ahora ya podríamos ejecutar el programa con este comando:
```bash
$ python main.py
```

Ahora nos dirigimos a postman para realizar las peticiones. Vamos a la sección de Header y colocamos los siguientes headers:
![Headers](./Images/image1.png)
El header `SOAPAction` es para indicarle al cliente cual función de nuestro servidor vamos a usar, hay que cambiarlo cada vez que vayas a hacer una petición diferente.

Ahora ponemos la url `http://localhost:8000/soap` y lo ponemos en peticiòn POST porque es la ùnica forma en la que funcionarà.

Luego tenemos que ir al Body para crear nuestra peticiòn, por ahora vamos a crear un usuario:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope
    xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:tns="http://localhost:8000/soap">
    <soapenv:Header/>
    <soapenv:Body>
        <tns:CrearUsuario>
            <tns:nombre>Isaac</tns:nombre>
            <tns:email>isaac@example.com</tns:email>
            <tns:edad>22</tns:edad>
        </tns:CrearUsuario>
    </soapenv:Body>
</soapenv:Envelope>
```
Y la respuesta se vería tal que así:
![respuesta1](./Images/image2.png)

Ahora para obtener todos los usuarios creamos la siguiente petición:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope
    xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:tns="http://localhost:8000/soap">
    <soapenv:Header/>
    <soapenv:Body>
        <tns:ObtenerUsuario />
    </soapenv:Body>
</soapenv:Envelope>
```
Y esta sería la respuesta:
![respuesta2](./Images/image3.png)

Ahora obtendremos solo un usuario:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope
    xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:tns="http://localhost:8000/soap">
    <soapenv:Header/>
    <soapenv:Body>
          <tns:ObtenerUsuarioPorId>
            <tns:id>2</tns:id>
          </tns:ObtenerUsuarioPorId>
    </soapenv:Body>
</soapenv:Envelope>
```
![respuesta3](./Images/image4.png)

Y ahora borraremos un usuario
```xml
<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope
    xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:tns="http://localhost:8000/soap">
    <soapenv:Header/>
    <soapenv:Body>
          <tns:BorrarUsuario>
            <tns:id>6</tns:id>
          </tns:BorrarUsuario>
    </soapenv:Body>
</soapenv:Envelope>
```
![respuesta4](./Images/image5.png)

Y por ultimo actualizaremos un usuario, en este caso actualizaré mi usuario:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope
    xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:tns="http://localhost:8000/soap">
    <soapenv:Header/>
    <soapenv:Body>
          <tns:ActualizarUsuario>
            <tns:id>1</tns:id>
            <tns:nombre>Isaac Zamora</tns:nombre>
            <tns:email>isaaczamora@example.com</tns:email>
            <tns:edad>22</tns:edad>
          </tns:ActualizarUsuario>
    </soapenv:Body>
</soapenv:Envelope>
```
![respuesta5](./Images/image6.png)

Eso es todo, espero les funcione.