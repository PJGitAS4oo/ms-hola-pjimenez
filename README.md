# ms-hola-pjimenez

Microservicio HTTP en Python que expone `/hola` y consulta el servicio interno
`ms-chao` mediante la variable de entorno `CHAO_URL`. Usa solo la librería
estándar de Python y escucha en `0.0.0.0:8000` por defecto. El puerto se
configura con `PORT` y debe ser mayor que 1024.

## Probar en local junto a ms-chao

Requiere Python 3.12 o posterior. Ejecuta cada servicio en una terminal
separada desde la raíz de su repositorio.

Primero inicia `ms-chao` en el puerto `8001`:

```powershell
$env:PORT = "8001"
python ..\ms-chao-pjimenez\master.py
```

Inicia `ms-hola` en otra terminal, configurando la URL de `ms-chao`:

```powershell
$env:CHAO_URL = "http://localhost:8001"
$env:PORT = "8000"
python master.py
```

Prueba los endpoints:

```powershell
curl http://localhost:8000/live
# ok
curl http://localhost:8000/hola
# hola > chao
```

## Construir y ejecutar con Docker

```bash
docker build -t ms-hola-pjimenez .
docker run --rm -p 8000:8000 -e CHAO_URL=http://host.docker.internal:8001 ms-hola-pjimenez
```

Este comando asume Docker Desktop y que `ms-chao` escucha en el puerto `8001`
del host.

La imagen parte de `python:3.12-slim`; la aplicación no necesita privilegios
de root ni escribe archivos en tiempo de ejecución, por lo que funciona con el
UID aleatorio asignado por OpenShift.

## Desplegar y probar en OpenShift

El workflow de GitHub Actions se ejecuta en cada `push` a `master`. Construye
y publica `pjdckas4oo/ms-hola-pjimenez:<commit-sha>` en Docker Hub, aplica los
manifiestos de `k8s/` y actualiza la imagen del Deployment `ms-hola`.
El ConfigMap configura `CHAO_URL` como `http://ms-chao:8000`, usando el Service
interno del otro microservicio.

Configura estos GitHub Actions secrets en el repositorio:

| Secret | Valor |
| --- | --- |
| `DOCKERHUB_PAT` | Docker Hub Personal Access Token con permiso para publicar imágenes |
| `OPENSHIFT_SERVER` | URL del API server del clúster OpenShift |
| `OPENSHIFT_TOKEN` | Token de acceso de OpenShift con permisos para desplegar |
| `OPENSHIFT_NAMESPACE` | Namespace de destino; para este proyecto: `pjimenez-dev` |

Después del despliegue, obtén el host de la Route con `oc get route ms-hola` y
prueba el endpoint público:

```text
https://<host>/hola
```