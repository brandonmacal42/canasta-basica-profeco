from config import canasta as c


def test_hay_24_productos():
    assert len(c.CANASTA) == 24


def test_reglas():
    assert c.azucar("Bolsa Plástico 900 Gr. Estándar")
    assert not c.azucar("Bolsa 500 Gr. Mascabado")
    assert c.huevo("Paquete C/12 Blanco")
    assert not c.huevo("Paquete C/12 Rojo")
    assert c.frijol("Bolsa 900 Gr. Negro")
    assert not c.frijol("Bolsa 1 Kg. Negro. Jamapa")
    assert c.pollo("1 Kg. Granel. Entero")
    assert not c.pollo("1 Kg. Granel. Pechuga Sin Hueso (Sin Piel)")
    assert c.cerdo("1 Kg. Granel. Chuleta Natural")
    assert not c.cerdo("1 Kg. Granel. Chuleta Ahumada o Entrecot Ahumado")
    assert c.res("1 Kg. Granel. Bistec Corte Delgado o Bistec")
    assert not c.res("1 Kg. Granel. Carne para Asar")
    assert c.papel("Paquete 4 Rollos. 200 Hojas Dobles")
    assert not c.papel("Paquete 4 Rollos. Xxl Hojas Dobles")
    assert c.pasta("Paquete 200 Gr. Spaghetti")
    assert not c.pasta("1 Kg. Granel. Incluye Pasta Larga")