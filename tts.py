#pip install librosa soundfile
#pip install pydub
#pip install playsound
import subprocess
import os
import sys
import re
import librosa
import librosa.display
import numpy as np
import soundfile as sf
from pydub import AudioSegment
from playsound import playsound


def renombrarAudio(output_path):
    """
    Cambia el nombre del archivo de audio para incluir '-pregunta' al final.
    
    :param output_path: Ruta del archivo generado.
    """
    # Separar el nombre y la extensión
    directorio, nombre = os.path.split(output_path)
    nombre_sin_extension, extension = os.path.splitext(nombre)

    # Crear el nuevo nombre
    nuevo_nombre = f"{nombre_sin_extension}pregunta{extension}"
    nueva_ruta = os.path.join(directorio, nuevo_nombre)

    # Renombrar el archivo
    os.rename(output_path, nueva_ruta)
    print(f"Audio modificado guardado en: {nueva_ruta}")

def comprobarSecuencia(secuencia):
    """
    Comprueba que se cumplan las restricciones del lenguaje y que la longitud sea adecuada
    """
    caracteres = "aAbflmts?"

    if(len(secuencia) > 30):
        return False

    if(secuencia[0] == 'm' or secuencia[0] == 'M'):
        return False

    if("ms" in secuencia):
        return False

    if(secuencia[len(secuencia)-1] in "bflmt"):
        return False

    if(len(secuencia) > 30):
        return True

    if(all(c in caracteres for c in secuencia)):
        return True


def generarDifonos(secuencia):
    """"
    Genera los dífonos uniendo la sílaba actual con la anterior a excepción del primer y último dífono
    Se añade un guión al final para indicar que el dífono posee la vocal acentuada
    """
    difonos = []
    # Primer difono
    if(secuencia[0] == 'A'):
        difonos.append(f"_{secuencia[0]}-")
    else:
        difonos.append(f"_{secuencia[0]}")

    # Difonos restantes
    for i in range(1,len(secuencia)):
        if(secuencia[i-1] == 'A' or secuencia[i] == 'A'):
            difonos.append(f"{secuencia[i-1]}{secuencia[i]}-")
        else:
            difonos.append(f"{secuencia[i-1]}{secuencia[i]}")

    # Ultimo difono
    if(secuencia[len(secuencia)-1] == 'A'):
        difonos.append(f"{secuencia[len(secuencia)-1]}_-")
    else:
        difonos.append(f"{secuencia[len(secuencia)-1]}_")

    print(difonos)
    return difonos


def concatenarDifonos(difonos, folder, output_file, pregunta):
    """
    Función para concatenar una secuencia de difonos y generar un archivo de sonido final.
    
    :param difonos: Lista con los nombres de los archivos de difonos (sin extensión).
    :param folder: Carpeta donde se encuentran los archivos de audio.
    :param output_file: Nombre del archivo de salida.
    """
    # Inicializar el primer archivo de audio
    audio_final = AudioSegment.from_wav(folder + difonos[0] + '.wav')
    
    # Iterar sobre los demás difonos y concatenarlos
    for difono in difonos[1:]:
        # Cargar el archivo de audio
        audio_difono = AudioSegment.from_wav(folder + difono + '.wav')
        # Concatenar
        audio_final += audio_difono

    # Exportar el audio concatenado
    audio_final.export(f"{output_file}.wav", format="wav")
    
    if pregunta:
        return modificarPregunta(output_file)
    else:
        print(f'Archivo modificado guardado en: {output_file}.wav')
        return f"{output_file}.wav"


def modificarPregunta(audio_path):
    # Comando de Praat a ejecutar
    comando = [
        "praat",  # Nombre del ejecutable de Praat (asegurarse de que esté en el PATH)
        "extraer-pitch-track.praat",  # Script de Praat
        f"{audio_path}.wav",  # Archivo de entrada
        f"{audio_path}.PitchTier",  # Archivo de salida
        "50",  # Mínimo de pitch (en Hz)
        "300"  # Máximo de pitch (en Hz)
    ]

    # Llamar al comando de Praat desde Python
    print(comando)
    subprocess.run(comando)

    tiempos, pitches = leer_pitch_tier(f"{audio_path}.PitchTier")

    tiempos, pitches = modificar_pitch_para_pregunta(tiempos, pitches, 1.5, 2.0)

    guardar_pitch_tier(f"{audio_path}.PitchTier", f"{audio_path}-pregunta.PitchTier", tiempos, pitches)

    # Comando para resintetizar el audio con el pitch modificado
    comando_resintetizar = [
        "praat",  # Ejecutable de Praat
        "reemplazar-pitch-track.praat",  # Script de Praat
        f"{audio_path}.wav",  # Archivo de audio original
        f"{audio_path}-pregunta.PitchTier",  # Archivo PitchTier modificado
        f"{audio_path}-pregunta.wav",  # Archivo de salida con el audio resintetizado
        "50",  # Mínimo de pitch (Hz)
        "300"  # Máximo de pitch (Hz)
    ]

    # Ejecutar el comando
    print(comando_resintetizar)
    subprocess.run(comando_resintetizar)

    return f"{audio_path}-pregunta.wav"


def leer_pitch_tier(archivo_pitch):
    """
    Lee un archivo PitchTier y devuelve los valores de tiempo y pitch.
    """
    tiempos = []
    pitches = []
    
    with open(archivo_pitch, 'r') as f:
        lineas = f.readlines()
        
        i = 0
        while i < len(lineas):
            linea = lineas[i]
            
            # Buscar líneas que comienzan con 'points ['
            if linea.startswith("points ["):
                # Asegurarnos de que las siguientes dos líneas contengan los valores de tiempo y pitch
                if i + 2 < len(lineas):  # Verificar que haya suficientes líneas siguientes
                    tiempo_linea = lineas[i+1].strip()  # Línea con el tiempo
                    pitch_linea = lineas[i+2].strip()  # Línea con el valor del pitch
                    
                    # Extraemos los valores de las líneas
                    try:
                        tiempo = float(tiempo_linea.split('=')[1].strip())  # Obtener el tiempo
                        pitch = float(pitch_linea.split('=')[1].strip())  # Obtener el pitch
                        tiempos.append(tiempo)
                        pitches.append(pitch)
                    except ValueError:
                        # Si no se puede convertir los valores, los saltamos
                        pass
                i += 3  # Saltamos a la siguiente línea después de procesar un punto
            else:
                i += 1  # Continuamos con la siguiente línea si no es un punto de pitch

    return tiempos, pitches


def modificar_pitch_para_pregunta(tiempos, pitches, factor_final=1.5, duracion_final=2.0):
    """
    Modifica los valores de pitch para simular una pregunta.
    Se aumenta el pitch en la parte final del audio.
    
    :param tiempos: Lista de tiempos.
    :param pitches: Lista de valores de pitch.
    :param factor_final: El factor por el cual aumentar el pitch al final.
    :param duracion_final: La duración (en segundos) de la parte final que se modificará.
    :return: Lista de nuevos valores de pitch.
    """
    # Verificar si las listas de tiempos y pitches no están vacías
    if not tiempos or not pitches:
        raise ValueError("Las listas de tiempos y pitches no pueden estar vacías")

    # Determinar la posición de inicio para la parte final
    ultimo_tiempo = tiempos[-1]
    tiempo_inicio_final = ultimo_tiempo - duracion_final
    
    # Modificar los valores de pitch en la parte final
    for i in range(len(tiempos)):
        if tiempos[i] >= tiempo_inicio_final:
            # Aplicar un factor progresivo de aumento de pitch al final
            # Aumentar el pitch de forma gradual en la parte final
            pitch_factor = factor_final * (tiempos[i] - tiempo_inicio_final) / duracion_final
            pitches[i] *= pitch_factor
    
    return  tiempos,pitches


def guardar_pitch_tier(archivo_entrada, archivo_salida, nuevo_tiempos, nuevo_pitches):
    """
    Modifica un archivo PitchTier con nuevos valores de tiempo y pitch, y lo guarda con la misma estructura.
    
    :param archivo_entrada: Ruta al archivo PitchTier original.
    :param archivo_salida: Ruta para guardar el archivo PitchTier modificado.
    :param nuevo_tiempos: Lista con los nuevos valores de tiempo.
    :param nuevo_pitches: Lista con los nuevos valores de pitch correspondientes.
    """
    with open(archivo_entrada, 'r') as entrada:
        lineas = entrada.readlines()

    puntos_modificados = iter(zip(nuevo_tiempos, nuevo_pitches))
    with open(archivo_salida, 'w') as salida:
        for i, linea in enumerate(lineas):
            if "number =" in linea:  # Línea con el tiempo
                tiempo, pitch = next(puntos_modificados)
                salida.write(f"    number = {tiempo}\n")
            elif "value =" in linea:  # Línea con el pitch
                salida.write(f"    value = {pitch}\n")
            else:
                salida.write(linea)


def main(file_name, secuencia):
    """
    Crea un archivo con el nombre dado con la conacatenacion de los difonos.
    """
    try:
        pregunta = False
        
        # Comprueba las restricciones de la secuencia
        if(comprobarSecuencia(secuencia)):
            # Comprueba si es una pregunta
            if secuencia[len(secuencia)-1] == '?':
                secuencia = secuencia[:-1]
                pregunta = True
            
            # Genera los difonos que componen la secuencia
            difonos = generarDifonos(secuencia)
            
            # Concatena los difonos para generar el audio y tiene en cuenta si es una pregunta
            rutaFinal = concatenarDifonos(difonos, 'difonos/', file_name, pregunta)
        
            print("¿Desea reproducir el audio generado? (s/n) ")
            opc = input()
            print(rutaFinal)

            if opc == 's':
                # Se llama a playsound para reproducir el audio
                playsound(rutaFinal)

        else:
            raise ValueError("La cadena no es correcta, se generó una excepción.")

        print(f"Archivo '{rutaFinal}' creado con éxito.")
    except Exception as e:
        print(f"Error al crear el archivo '{file_name}': {e}")
    except ValueError as e:
        print(f"Error al crear el archivo '{file_name}': {e}")
    
if __name__ == "__main__":
    # Verifica si se pasaron los argumentos correctos desde la línea de comandos
    if len(sys.argv) != 3:
        print("Uso: python tts.py <nombre_archivo> <contenido>")
        sys.exit(1)

# Argumentos desde la línea de comandos
file_name = sys.argv[1]
secuencia = sys.argv[2]

# Crear el archivo con el contenido dado
main(file_name, secuencia)


