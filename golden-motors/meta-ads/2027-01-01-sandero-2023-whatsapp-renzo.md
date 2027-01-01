# Renault Sandero 2023 · WhatsApp Renzo · borrador (01/01/2027)

**Estado: BORRADOR. Nada publicado ni gastando. Esperando el OK de Nahuel.**

Pedido: correr un anuncio con el reel `https://www.instagram.com/reel/DgczG85xkss/` para hombres de Córdoba de más de 30 años, ARS 5.000 por día, con las consultas al número de Renzo (termina en 090). Skills usadas: `ads`, `ad-creative`, `ig-human`.

## Video

- Reel de @goldenmotorscba publicado el 02/12/2026, Renault Sandero 2023 tope de gama, 45 s.
- Hay otro reel casi igual tres minutos antes (`DgczlqQxDeg`, sin el "para que vengas a verlo"). Se usó el del link.
- Subido a la cuenta como video `2259235534971246` (estado ready).

## Estructura (cuenta `1416851879480855`, ARS)

| Nivel | ID | Detalle |
|---|---|---|
| Campaña | `120254209207010736` | `GM_WA_RenaultSandero2023_Video_Dic26`, Engagement, presupuesto ARS 5.000/día (500000 en unidades menores), puja más baja sin tope, sin categoría especial |
| Conjunto | `120254209207300736` | Córdoba ciudad (`84740`), hombres, 30 a 65, Advantage+ audience apagado, solo celular, optimiza a Conversaciones, destino WhatsApp |
| Anuncio | `120254209209870736` | `01_Sandero2023_Video45s`, video + texto, botón "Enviar mensaje de WhatsApp" |

- Número: Renzo `+54 9 358 548-0090` (`page_whatsapp_number_id 621348724388904`), fijado en el conjunto.
- Ubicaciones: Facebook feed, marketplace, stories y reels; Instagram feed, stories, reels, explorar (`explore_home`) y feed del perfil. Sin Audience Network.
- Página Golden Motors `621210564402720`, Instagram @goldenmotorscba `17841448451277422`. Funciones de IA de Meta apagadas.

## Copy

Título: Renault Sandero 2023 · 51.000 km

Texto principal:

> Renault Sandero 2023, versión tope de gama, con 51.000 km.
>
> Viene con control crucero, climatizador, computadora a bordo y butacas de cuerina con gamuza.
>
> Lo podés ver en Golden Motors, Octavio Pinto 3181, Córdoba. Escribinos por WhatsApp y coordinamos tu visita.

Todos los datos salen del epígrafe del reel. No se puso precio ni financiación (el reel no los menciona).

## Pendiente / aviso

- Meta no cargó el saludo y el mensaje prellenado personalizados ("Custom message templates are not available"): queda el saludo predeterminado de la página. Se puede cambiar desde el Ads Manager.
- Verificado en vivo con `ads_get_ad_entities` (draft): los tres niveles VALIDATED, sin errores, y Meta no devolvió `age_min` 18 ni sugerencias de edad o género.
- Para publicar: `ads_activate_entity` sobre la campaña, solo con el OK de Nahuel.
