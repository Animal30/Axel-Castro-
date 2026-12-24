# Planes de edicion de las presentaciones de Navidad (Isa Franco, material del 23-12-2026)
# Cada segmento: (clip de audio, a0, a1, visuales, opciones)
#   visuales: lista de (clip, inicio, duracion) que cubren el segmento en orden; '=' = imagen nativa del mismo clip en sincronia
#             (inicio None = sincronia con el audio); la ultima duracion None = lo que falte.
#   opciones: 'eng' = sonido del motor (sin subtitulos, musica muda), 'z' = zoom (punch-in), 'mv' = altura subtitulo
P = {}
P['crono110'] = dict(
  title=('KELLER', 'CRONO 110'), music='linus', cover=('0556', 3.9, 360),
  segs=[
    ('0555', 0.00, 3.84, [('=', None, None)], {}),                        # Se viene la fiesta y estas pensando en hacer un regalo, mira esta Keller que tengo
    ('0555', 3.96, 6.16, [('=', None, None)], {}),                        # es 110, full, tope de gama (la camara va a la moto de frente)
    ('0555', 6.24, 8.58, [('0555', 8.75, None, {'bz': 1.10, 'ay': 1.0})], {}),                     # freno de discos en ambas ruedas -> disco delantero
    ('0555', 8.60, 10.42, [('0570', 2.05, None)], {}),                    # tablero digital -> tablero que se enciende
    ('0555', 10.78, 14.06, [('0553', 0.40, None)], {}),                   # iluminacion full LED -> frente con optica LED y logo Keller
    ('0555', 14.10, 16.70, [('0553', 3.38, None)], {}),                   # moto super comoda -> la misma toma se abre a la moto entera de frente (0554 y 0556 8-10 tienen gente en la vidriera)
    ('0555', 16.70, 21.54, [('0556', 15.90, 3.00, {'bz': 1.15, 'ay': 1.0}), ('0552', 0.00, None)], {}),  # asiento antideslizante -> asiento (desde 15.90: antes habia una mano; zoom abajo para sacar el reflejo de la vidriera)
    ('0556', 17.54, 21.92, [('0554', 2.82, 2.10), ('0555', 14.45, None)], {}),   # delivery, caja -> lateral con parrilla y asiento con parrilla
    ('0556', 22.00, 23.96, [('0551', 0.00, None)], {}),                   # super completa -> moto entera
    ('0557', 0.64, 4.42, [('=', None, None)], {}),                        # en cualquier concesionario arriba de los 2 millones
    ('0557', 4.42, 7.22, [('0592', 32.80, 2.00), ('=', None, None)], {}),  # pero aca si la venis a buscar para las fiestas -> motos del local en la vidriera
    ('0557', 7.22, 9.48, [('=', None, None)], {}),                        # la tenes en 1.930.000
    ('0563', 0.00, 0.77, [('=', None, None)], {'xo': True}),                        # Veni a buscarla (sin 'manana')
    ('0563', 1.12, 2.04, [('=', None, None)], {'xi': True}),                        # y te la llevas
  ])
P['stratus'] = dict(
  title=('KELLER', 'STRATUS PLUS 150'), music='bookert', cover=('0576', 1.6, 470),
  segs=[
    ('0574', 0.00, 3.90, [('=', None, None)], {}),                        # Se viene la epoca de fiesta y todavia no te compraste tu moto, mira lo que tengo para mostrarte
    ('0574', 4.08, 6.28, [('=', None, None)], {}),                        # Este es un modelo de Keller cilindrada 150
    ('0574', 6.90, 8.16, [('=', None, None)], {}),                        # es un Stratus Plus
    ('0574', 8.56, 12.54, [('0577', 0.00, None)], {}),                    # freno de disco en la rueda delantera -> rueda delantera con disco
    ('0575', 0.00, 1.00, [('0574', 12.15, None)], {}),                    # Llantas de aleacion (toma corregida) -> lateral con las dos llantas
    ('0574', 13.56, 14.80, [('0574', 13.21, None)], {}),                  # en ambas ruedas
    ('0574', 14.86, 17.34, [('0574', 20.85, None)], {}),                  # el tablero es digital -> tablero encendido (sin la mano)
    ('0574', 18.46, 22.50, [('0579', 1.10, 1.50), ('0574', 24.50, None)], {'eng': 19.30}),  # Escucha como suena + motor
    ('0574', 30.76, 33.42, [('=', None, None)], {}),                      # Te sale 2.280.000
    ('0576', 3.79, 7.74, [('=', None, None)], {'xo': True}),                        # Podes abonarla en efectivo con descuento y si no en comodas cuotas con tarjeta
    ('0576', 0.52, 3.78, [('=', None, None)], {'z': 1.12, 'xo': True}),               # Asi que si te gusto esta moto no dudes en dejarme tu mensaje
  ])
P['quasar'] = dict(
  title=('KELLER', 'QUASAR 250'), music='sarajevo', cover=('0585', 4.2, 345),
  segs=[
    ('0582', 0.00, 1.64, [('=', None, None)], {}),                        # Cuanto pensas que sale esta 250?
    ('0582', 2.16, 3.36, [('=', None, None)], {}),                        # Pensa un numero y quedate
    ('0585', 0.00, 4.60, [('=', None, None)], {}),                        # Para los moteros y los amantes de la ruta, les presento esta Keller Quasar cilindrada 250
    ('0585', 5.20, 10.48, [('=', None, 4.20), ('0593', 14.45, None)], {}),  # cajita para el casco y la campera -> baul (despues de que pasa el motociclista)
    ('0585', 10.70, 12.54, [('0593', 11.55, None)], {}),                  # asiento super comodo -> asiento
    ('0585', 12.54, 14.96, [('0581', 14.80, None)], {}),                  # tablero digital -> tanque y tablero (0594 tenia un chico parado)
    ('0585', 15.30, 17.72, [('0585', 18.25, 1.30), ('0593', 13.10, None)], {}),  # freno de disco en ambas ruedas -> disco delantero y trasero
    ('0580', 15.22, 18.98, [('=', None, None)], {}),                      # Tiene mucha fuerza, esta hermosa, veni escucha como suena
    ('0580', 18.98, 21.60, [('0593', 8.80, None)], {'eng': True}),           # motor
    ('0587', 0.00, 2.34, [('=', None, None)], {'xo': True}),                        # Esta moto vale 4 millones y medio
    ('0587', 2.38, 5.34, [('0595', 3.80, None)], {}),                     # pero por estar en las epocas de fiestas tenemos un precio promocional -> 3/4 frente al arbolito (0595 2.2+ tenia reflejos)
    ('0587', 5.42, 8.16, [('=', None, None)], {}),                        # Por 4.100.000 pesos te la llevas
    ('0586', 10.12, 13.36, [('=', None, None)], {}),                      # Podes traer efectivo, te hacemos un descuento y abonar en cuotas
    ('0589', 0.00, 3.60, [('=', None, None)], {}),                        # Dejanos un mensaje por privado, agendamos una visita y la retiras
  ])
