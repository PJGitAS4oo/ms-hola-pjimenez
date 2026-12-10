# ms-hola-pjimenez

Microservicio HTTP en Python para el proyecto final de OpenShift. Usa solo la
librería estándar, escucha en `0.0.0.0:8000` por defecto y permite configurar
el puerto con `PORT` (debe ser mayor que 1024).

- `GET /live` responde `ok`.
- `GET /hola` consulta `${CHAO_URL}/chao` y responde, por ejemplo, `hola > chao`.

## Probar en local junto a ms-chao

Requiere Python 3.12 o posterior. Inicia `ms-chao` primero en una terminal,
escuchando en el puerto `8001`:

```bash
cd ms-chao-pjimenez
PORT=8001 python master.py
```

Inicia `ms-hola` en otra terminal, configurando la URL del servicio anterior:

```bash
cd ms-hola-pjimenez
CHAO_URL=http://localhost:8001 python master.py
```

Prueba los endpoints:

```bash
curl http://localhost:8000/live
# ok
curl http://localhost:8000/hola
# hola > chao
```

Para construir y ejecutar la imagen de `ms-hola`:

```bash
docker build -t ms-hola-pjimenez .
docker run --rm -p 8000:8000 -e CHAO_URL=http://host.docker.internal:8001 ms-hola-pjimenez
```

La URL de Docker anterior supone Docker Desktop y que `ms-chao` está disponible
en el host en el puerto `8001`.

La imagen parte de `python:3.12-slim`, no necesita privilegios root y evita
escrituras de bytecode durante la ejecución, para ser compatible con los UID
aleatorios de OpenShift.

## Desplegar y probar en OpenShift

En OpenShift, el ConfigMap define `CHAO_URL` como
`http://ms-chao:8000`, la dirección del Service interno del otro microservicio.
El workflow aplica todos los manifiestos de `k8s/`, incluida la Route HTTPS.
Después del despliegue, obtén el host de la Route y prueba:

```bash
oc get route ms-hola
curl https://<host>/hola
```

El workflow de GitHub Actions se ejecuta en cada `push` a `master`. Construye
y publica `pjdckas4oo/ms-hola-pjimenez:<commit-sha>` en Docker Hub, despliega
los manifiestos y actualiza la imagen del Deployment `ms-hola`.

Configura estos GitHub Actions secrets en el repositorio:

| Secret | Valor |
| --- | --- |
| `DOCKERHUB_PAT` | Docker Hub Personal Access Token con permiso para publicar imágenes |
| `OPENSHIFT_SERVER` | URL del API server del clúster OpenShift |
| `OPENSHIFT_TOKEN` | Token de acceso de OpenShift con permisos para desplegar |
| `OPENSHIFT_NAMESPACE` | Namespace de destino; para este proyecto: `pjimenez-dev` |
