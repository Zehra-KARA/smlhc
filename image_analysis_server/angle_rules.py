# -----------------------------
# angle_rules.py
# Baş pozisyonu doğrulama kuralları
# -----------------------------

# FRONT: 0 derece karşıya bakış
def is_front(yaw, pitch):
    return abs(yaw) < 10 and abs(pitch) < 12


# RIGHT 45°: +45 derece sağa dönüş
def is_right45(yaw, pitch):
    return abs(yaw - 45) < 12 and abs(pitch) < 15


# LEFT 45°: -45 derece sola dönüş
def is_left45(yaw, pitch):
    return abs(yaw + 45) < 12 and abs(pitch) < 15


# TOP (Vertex): Telefon yukarıda, pitch yaklaşık -90 derece
def is_top(yaw, pitch):
    # pitch -75 ile -105 arası normaldir
    return abs(pitch + 90) < 18


# BACK (Donör Bölgesi): pitch 160–200 derece bandında
def is_back(yaw, pitch):
    # pitch yaklaşık 180 derece kabul edilir
    return abs(pitch - 180) < 20
