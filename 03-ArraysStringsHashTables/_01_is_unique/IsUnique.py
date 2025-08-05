"""
Dado un método que recibe un String, comprobar si todos los carácteres so únicos o no

isUnique("abcde") => true
isUnique("abcded") => false

a: b c d e
b: c d e
Esta solución requiere dos bucles for anidados pero tiene una complejidad O(n^2)

Tabla Hash
Al insertar en la tabla validará si ya existe y nos devuelve un valor
La complejidad es líneal
"""

