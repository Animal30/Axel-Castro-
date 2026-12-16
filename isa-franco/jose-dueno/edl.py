# EDL de los 3 videos de José. (clip, inicio 1a palabra, fin ultima palabra, pic, opciones)
# Nahuel 16-12 22:43: V1 (el mas largo) solo tomas hechas con IA, V2 solo tomas reales nuestras; nunca mezclar.
# pic: None = José hablando; (clip, t, velocidad[, crop]) = b-roll que tapa toda la frase
V1 = [  # Trayectoria: de Honda, Kawasaki, Suzuki y Kymco a Keller
    ('c1', 15.16, 25.50, None, {'pre': 0.03}),         # Franco hace tantos años que estaba vendiendo motocicletas, pasando por Honda, Kawasaki, Suzuki, Kymco. Son todas marcas extraordinarias.
    ('c1', 25.80, 28.24, None),                        # Y ahora no tenemos poca cosa,
    ('c1', 28.30, 29.40, ('xa', 5.07, 0.69, 'crop=iw/1.18:ih/1.18:(iw-iw/1.18)/2:ih-ih/1.18,')),   # porque la gente de Keller -> IA: Exotic gris de frente con el emblema Keller
    ('c1', 29.46, 32.16, [('cf', 2.66, 1.0, 'crop=iw/1.12:ih/1.12:(iw-iw/1.12)/2:0,', 30.64), ('ms', 7.4, 1.0)]),   # IA: Crono Full de frente | Miracle roja 3/4 #   # ha hecho productos -> Crono Full 110 frente Keller | excepcionales -> Miracle 150 roja         # ha hecho productos excepcionales -> asiento Keller + SYGNUS (desde que el logo se ve entero)
    ('c1', 53.42, 56.94, None),                        # no todas las fábricas tienen la inquietud de hacer cosas
    ('c1', 57.68, 60.94, [('xa', 3.52, 0.72, 'crop=iw/1.3:ih/1.3:(iw-iw/1.3)/2:300,', 58.49), ('xu', 3.1, 1.0, '', 59.75), ('ms', 4.12, 1.0)]),   # IA: acabadas Exotic beige (emblema) | importantes Exotic bajo el agua | trascendentes Miracle negra #   # acabadas Sygnus | importantes Exotic | trascendentes Miracle          # acabadas, importantes, trascendentes -> lateral EXOTIC y escape cromado
    ('c1', 61.10, 62.30, None),                        # y esto lo están haciendo.
    ('c3', 45.18, 50.18, None),                        # Nosotros tenemos mucha experiencia en el tema de motos. Vale la pena que la gente venga y que vea
    ('c3', 50.26, 52.80, [('xa', 0.58, 1.0, 'crop=iw/1.18:ih/1.18:(iw-iw/1.18)/2:ih-ih/1.18,', 51.05), ('cf', 5.4, 1.0, '', 51.62), ('xa', 1.6, 1.0, 'crop=iw/1.18:ih/1.18:(iw-iw/1.18)/2:ih-ih/1.18,', 52.15), ('ms', 2.9, 1.0)]),   # IA: Exotic roja, Crono Full, Exotic gris, Miracle azul #   # los distintos productos de Keller: Crono Full, Miracle, Sygnus, Exotic           # los distintos productos de Keller -> filas del salon (c6 descartado: se ve gente afuera por la ventana)
]
V2 = [  # Keller honra a Córdoba
    ('c2', 7.82, 11.10, None, {'start': 7.70, 'cut': [(9.24, 9.50)]}),  # hoy día se habla mucho de (de,) Keller realmente.
    ('c2', 11.28, 13.26, ('e19', 5.9, 0.9, 'crop=iw/1.25:ih/1.25:(iw-iw/1.25)/2:ih-ih/1.25,')),     # Y Keller es un producto -> Exotic de frente con el emblema Keller
 ('c2', 13.70, 15.22, None),                  # que honra a Córdoba                        # Y Keller es un producto que honra a Córdoba
    ('c2', 15.72, 17.50, ('cy09', 0.2, 0.8)),          # en materia de calidad industrial -> motor/transmision
    ('c2', 17.72, 18.22, None),                        # honra.
    ('c2', 33.78, 35.74, ('cy08', 0.3, 1.0)),          # porque tiene cosas fantásticas -> tablero
    ('c3', 7.72, 11.74, None),                         # Realmente estamos muy conformes y muy contentos
    ('c3', 11.80, 15.68, [('mo', 6.0, 1.0, '', 12.89), ('ex07', 1.5, 1.0, '', 14.36), ('cy13', 0.3, 1.0)]),   # REALES: Miracle 150 roja (lateral), Exotic 3/4 del local, Sygnus #   # gama de productos: Miracle, Crono Full, Sygnus            # con la gama de productos que nos está proponiendo la gente de Keller -> salon
    ('c3', 16.12, 19.82, None),                        # que son personas entusiastas, que tienen mucho oficio.
    ('c3', 24.26, 25.88, None),                        # Para nosotros es un distingo
    ('c3', 26.06, 28.06, None),                        # poder representar la marca Keller (cierra con José: en el cartel IsaFranco Keller el subtitulo tapaba el logo)
]
V3 = [  # La invitación de José
    ('c5', 3.94, 6.24, None, {'pre': 0.03}),           # Esto es una recomendación de fondo.
    ('c5', 6.88, 8.50, None),                          # Es mi invitación a que vengan
    ('c5', 8.54, 11.22, ('i14', 2.6, 1.0), {'cut': [(8.65, 10.25)]}),   # a que vengan a (Carafa y: José se equivocó, el local es Santa Rosa y Sagrada Familia) Sagrada Familia            # a Carafa y Sagrada Familia -> frente del local con las motos y el cartel IsaFranco Keller
    ('c5', 11.30, 13.42, ('c7', 0.0, 1.0)),            # Van a encontrar las motos que están buscando -> salon
    ('c5', 13.96, 17.86, None),                        # van a encontrar el oficio, van a encontrar la sabiduría,
    ('c5', 19.54, 23.20, None),                        # los conocimientos (de) antaño que vienen de muy lejos.
    ('c1', 10.12, 11.24, None, {'end': 11.33}),        # Y eso para nosotros es un, (un)
    ('c1', 11.70, 13.28, None, {'start': 11.675}),     # gusto y compromiso serio.
    ('c5', 23.50, 27.56, None),                        # Así que vengan a ver y a sentir la experiencia de la moto.
]
