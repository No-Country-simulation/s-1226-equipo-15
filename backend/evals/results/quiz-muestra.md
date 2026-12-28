# Muestra de 20 preguntas para revisión manual

## 1. ¿Cuál es la función principal de la cláusula SELECT en una consulta SQL?
- Tipo: `short_answer` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, claridad

## 2. ¿Qué cláusula elimina filas duplicadas del resultado de una consulta?
- Tipo: `multiple_choice` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, claridad
- Opción: DISTINCT
- Opción: WHERE
- Opción: ORDER BY
- Opción: LIMIT

## 3. ¿Qué hace la cláusula DISTINCT en una sentencia SELECT?
- Tipo: `short_answer` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, claridad

## 4. ¿Cuál de las siguientes cláusulas filtra filas antes de aplicar ORDER BY o LIMIT?
- Tipo: `multiple_choice` · Dificultad: `media`
- Fuente: `sql-basico/where.md`
- Rúbrica: exactitud, claridad
- Opción: WHERE
- Opción: GROUP BY
- Opción: HAVING
- Opción: DISTINCT

## 5. Si deseas excluir ciertas filas antes de ordenar el resultado, ¿en qué cláusula debes colocar la condición?
- Tipo: `short_answer` · Dificultad: `media`
- Fuente: `sql-basico/where.md`
- Rúbrica: exactitud, claridad

## 6. Escribe la sintaxis básica para proyectar las columnas nombre y edad de la tabla empleados.
- Tipo: `short_answer` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, concisión

## 7. Al usar DISTINCT en una consulta que selecciona la columna ciudad de la tabla clientes, ¿qué ocurre con los valores repetidos?
- Tipo: `multiple_choice` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, claridad
- Opción: Se conservan todos los valores, incluidos los duplicados
- Opción: Se eliminan los valores duplicados, quedando solo valores únicos
- Opción: Se convierten todos los valores a mayúsculas
- Opción: Se ordenan alfabéticamente los valores

## 8. Si deseas excluir los registros cuyo salario sea menor a 5000, ¿qué cláusula y condición incluirías en la consulta?
- Tipo: `short_answer` · Dificultad: `media`
- Fuente: `sql-basico/where.md`
- Rúbrica: exactitud, formato

## 9. En una sentencia SQL típica, ¿qué cláusula aparece inmediatamente después de SELECT?
- Tipo: `multiple_choice` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, distracción
- Opción: FROM
- Opción: WHERE
- Opción: ORDER BY
- Opción: GROUP BY

## 10. Describe cómo combinarías SELECT DISTINCT con una condición de filtro para obtener valores únicos de la columna categoría donde el precio sea mayor a 100.
- Tipo: `short_answer` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: integración, precisión, concisión

## 11. En SQL, ¿qué cláusula se encarga de especificar qué columnas se devolverán en el resultado?
- Tipo: `multiple_choice` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, claridad
- Opción: SELECT
- Opción: WHERE
- Opción: ORDER BY
- Opción: GROUP BY

## 12. ¿Cuál de las siguientes afirmaciones describe correctamente la función de la cláusula DISTINCT?
- Tipo: `multiple_choice` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, concisión
- Opción: Elimina filas duplicadas del conjunto resultante
- Opción: Ordena los resultados alfabéticamente
- Opción: Filtra filas según una condición
- Opción: Agrupa filas por valores

## 13. Indica la cláusula que se utiliza para excluir filas que no cumplen una condición antes de ordenar o limitar el conjunto de resultados.
- Tipo: `short_answer` · Dificultad: `media`
- Fuente: `sql-basico/where.md`
- Rúbrica: exactitud, ortografía

## 14. Si deseas obtener solo los valores únicos de la columna "ciudad" de la tabla "clientes", ¿qué combinación de cláusulas deberías usar?
- Tipo: `multiple_choice` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, legibilidad
- Opción: SELECT DISTINCT ciudad FROM clientes
- Opción: SELECT ciudad FROM clientes WHERE DISTINCT
- Opción: WHERE DISTINCT ciudad FROM clientes
- Opción: SELECT ciudad FROM clientes ORDER BY DISTINCT

## 15. Menciona una ventaja de usar la cláusula DISTINCT al proyectar columnas en una consulta.
- Tipo: `short_answer` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: relevancia, concisión

## 16. ¿Cuál es el propósito de usar DISTINCT en una consulta que ya incluye una cláusula SELECT?
- Tipo: `multiple_choice` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, claridad
- Opción: Eliminar filas duplicadas del conjunto resultante
- Opción: Ordenar los resultados alfabéticamente
- Opción: Filtrar filas según una condición
- Opción: Limitar el número de filas devueltas

## 17. ¿En qué punto del procesamiento de una consulta SQL se aplica la cláusula WHERE?
- Tipo: `multiple_choice` · Dificultad: `media`
- Fuente: `sql-basico/where.md`
- Rúbrica: exactitud, claridad
- Opción: Después de ORDER BY
- Opción: Antes de ORDER BY y LIMIT
- Opción: Al final, justo antes de devolver los resultados
- Opción: Nunca se aplica

## 18. Menciona una ventaja de usar DISTINCT cuando se proyectan varias columnas en una consulta.
- Tipo: `short_answer` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, relevancia

## 19. ¿Cuál de las siguientes expresiones representa correctamente una condición en la cláusula WHERE para filtrar edades mayores a 30?
- Tipo: `multiple_choice` · Dificultad: `media`
- Fuente: `sql-basico/where.md`
- Rúbrica: exactitud, claridad
- Opción: edad > 30
- Opción: edad = 30
- Opción: edad < 30
- Opción: edad <> 30

## 20. Escribe la sintaxis mínima para combinar SELECT y DISTINCT en una consulta que devuelve la columna "ciudad" de la tabla "clientes".
- Tipo: `short_answer` · Dificultad: `media`
- Fuente: `sql-basico/select.md`
- Rúbrica: exactitud, sintaxis
