# Publicar Vepathos en el directorio de ChatGPT

Guía según la documentación de OpenAI leída el 2026-12-24
([envío](https://developers.openai.com/plugins/deploy/submission),
[reglas](https://developers.openai.com/plugins/plugin-guidelines)). El paquete vive en `chatgpt-plugin/`.
Contraseñas y códigos de verificación van solo en el portal o en el servidor, nunca en git.

Armar el ZIP:

```bash
python3 scripts/build_chatgpt_plugin.py
```

Valida límites y casos de prueba y deja `dist/vepathos-chatgpt-<versión>.zip`. En cada envío hay que subir
`version` en `chatgpt-plugin/plugin.json`.

## Antes de enviar

- [ ] Identidad verificada en OpenAI (Settings → Organization → General). El nombre público sale de ahí.
- [ ] Proyecto con residencia de datos global: los de la UE no pueden enviar plugins con MCP.
- [ ] Dominio verificado: `OPENAI_APPS_CHALLENGE` en el `.env` de producción del MCP.
- [ ] Servidor desplegado con `import_deliveries` y `update_import_mapping` destructivas y sin enlaces a facturación (regla 5.1 de OpenAI):
      los dos cambios están en el código, falta desplegarlos antes del escaneo.
- [ ] La política de privacidad menciona el canal de asistentes de IA y sus plazos.
- [ ] Cuenta de revisión con email y contraseña, sin código por mail ni SMS, sin captcha que bloquee, con un
      vehículo, un depósito y un plan guardados, paradas disponibles y lugar para guardar otro vehículo.
- [ ] Los 5 casos positivos y los 3 negativos corridos con esa cuenta, en ChatGPT web y móvil.
- [ ] Video grabado, con un enlace que se abra sin iniciar sesión.

## Detalles para el revisor (portal → Review details)

```text
Login URL: https://api.vepathos.com
Email and password: provided in the credential fields.

1. Connect the plugin and sign in with email and password. Do not use Google sign-in.
2. Select Allow on the consent screen.
3. Run the test cases in any order. The account already has a saved vehicle, a depot and a plan.

No verification code is required. The test account contains sample data only.
Test case 3 uses 6 stops of the monthly allowance and saves a plan. Test case 4 creates a plan from three rows.
Test case 5 saves a vehicle; if it was run before, the plugin reports that the vehicle already exists.
```

## Guion del video (3 a 4 minutos)

Grabá la pantalla de ChatGPT con la cuenta de revisión y las tools de la versión que se envía. No muestres la
contraseña ni datos de clientes. OpenAI pide mostrar los usos principales en las plataformas donde funcione, así
que repetí al menos un caso en el celular.

1. Conectar Vepathos: iniciar sesión y aceptar los permisos (cortá la parte de la contraseña).
2. Caso 1: cuenta, flota y planes.
3. Caso 2: direcciones, y la que no se encuentra.
4. Caso 3: el costo en paradas, el "yes" y el resultado.
5. "Create a public Vepathos map link for that route": el enlace, su vencimiento a las 48 horas y el mapa abierto.
6. Caso 4: importar los pedidos pegados.
7. Caso 5: guardar el vehículo, con confirmación.
8. Un caso negativo: pedir que avise a los clientes por mensaje.

## Justificaciones de las tools, si el portal las pide

Las reglas dicen que ya no son obligatorias, pero la página de errores todavía las lista.

| Tool | Read only | Destructive | Open world | Justification |
|---|---|---|---|---|
| `get_account` | true | false | false | Reads the plan and usage of the connected account. Changes nothing. |
| `list_fleet` | true | false | false | Lists vehicles, depots and fleets saved in the connected account. |
| `list_plans` | true | false | false | Lists plans saved in the connected account. |
| `list_datasets` | true | false | false | Lists imports in the connected account. |
| `list_automations` | true | false | false | Lists automations in the connected account. |
| `get_optimization_result` | true | false | false | Reads the status and result of a run in the connected account. |
| `get_import_result` | true | false | false | Reads the status and counts of an import in the connected account. |
| `get_geocode_result` | true | false | false | Reads the status and result of an address lookup. |
| `optimize_routes` | false | true | false | Starts a run, uses the account's stops and saves a plan. Destructive because it replaces a plan's previous result and, when the plan library is full, the oldest plan. Limited to the connected account; the assistant asks before running. |
| `import_deliveries` | false | true | true | Creates a plan from the user's file, link or rows. Destructive because with a plan_id it replaces that plan's stops. Open world because it can fetch a URL the user provides. |
| `update_import_mapping` | false | true | false | Corrects how the columns of an import are read. Destructive because the corrected rows replace the stops of the plan the import loaded into. Limited to the connected account. |
| `geocode_addresses` | false | false | false | Starts an address lookup job that uses the account's import allowance. Changes no saved plan. |
| `manage_catalog` | false | true | false | Creates or updates a vehicle, depot or fleet in the connected account. Destructive because an update overwrites earlier values. |
| `create_automation` | false | false | false | Creates an automation, disabled until the user turns it on. |
| `create_optimization_map` | false | false | true | Creates a public map link for a finished route, on request. Open world because anyone with the link can view it. The link expires after 48 hours. |

## Orden en el portal

1. Subir el ZIP al plugin Vepathos existente y esperar los controles. El portal exige que `name` sea el del plugin existente (`app-6ab548…`) y que `mcp.json` no traiga autenticación: usa la ya configurada.
2. **MCPs** → servidor → **Connect**: verificar el dominio, iniciar sesión y revisar el escaneo.
3. **Review details**: credenciales, instrucciones y enlace del video.
4. **Submit for review**. La respuesta llega por mail; OpenAI no da plazos.
5. Con la aprobación, **Publish plugin**: no se publica solo.

Publicada, cualquiera la encuentra buscando "Vepathos". Que ChatGPT la sugiera por su cuenta lo decide OpenAI según
su utilidad y la satisfacción de los usuarios; no se puede pedir.
