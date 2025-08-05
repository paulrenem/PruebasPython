import pyodbc
import logging
from typing import List, Tuple, Any, Optional

# Configuración básica del logger. En una aplicación real, esto se haría
# una vez al inicio de la aplicación en un módulo de configuración.
# Aquí se configura para que los mensajes de log sean visibles en la consola.

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class SQLServerConnector:
    """
    Clase que gestiona la conexión y las operaciones básicas con una base de datos SQL Server.
    Implementa el protocolo de gestor de contexto para asegurar el cierre automático de la conexión.
    """
    def __init__(self, server: str, database: str, username: str, password: str, driver: str = '{ODBC Driver 17 for SQL Server}'):
        """
                Inicializa una nueva instancia del conector SQL Server con los parámetros de conexión.

                Args:
                    server (str): El nombre del servidor o la dirección IP de la instancia de SQL Server.
                                  Ej: 'localhost', '192.168.1.10', 'NOMBRE_DE_TU_PC\\SQLEXPRESS'.
                    database (str): El nombre de la base de datos a la que se desea conectar.
                    username (str): El nombre de usuario para la autenticación en SQL Server.
                    password (str): La contraseña para el usuario especificado.
                    driver (str, optional): El nombre del driver ODBC para SQL Server.
                                            Por defecto es '{ODBC Driver 17 for SQL Server}'.
                                            Asegúrate de que este driver esté instalado en tu sistema.
                """
        self.server = server
        self.database = database
        self.username = username
        self.password = password
        self.driver = driver
        self.conn: Optional[pyodbc.Connection] = None  # La conexión se inicializa como None

    def __enter__(self) -> 'SQLServerConnector':
        """
        Método que permite usar la clase con un 'with statement'.
        Intenta establecer la conexión al entrar en el bloque 'with'.

        Returns:
            SQLServerConnector: La propia instancia del conector si la conexión es exitosa.

        Raises:
            pyodbc.Error: Si ocurre un error al intentar establecer la conexión.
        :return:
        """
        if not self.connect():
            # Si connect() devuelve False (conexión fallida), levantamos una excepción.
            # Podríamos lanzar un error más específico o el mismo error de pyodbc
            # si lo capturamos y re-lanzamos en connect(). Para simplicidad aquí,
            # asumimos que connect ya loguea el error.
            raise ConnectionError(f"No se pudo establecer la conexion a la base {self.database} en el servidor {self.server}")
        return self

    def __exit__(self, exc_type: Optional[type], exc_val: Optional[Exception], exc_tb: Optional[Any]) -> bool:
        """
        Método que se ejecuta automáticamente al salir del bloque 'with'.
        Asegura que la conexión a la base de datos se cierre.

        Args:
            exc_type (Optional[type]): El tipo de excepción si ocurrió una, None si no.
            exc_val (Optional[Exception]): La instancia de la excepción, None si no.
            exc_tb (Optional[Any]): El traceback del error, None si no.

        Returns:
            bool: True si la excepción fue manejada (no se propaga), False si no (se propaga).
                  En este caso, siempre devolveremos False para permitir la propagación.
        :param exc_type:
        :param exc_val:
        :param exc_tb:
        :return:
        """
        self.disconnect()
        return False  # False indica que si hubo una excepción, se propague.

    def connect(self) -> bool:
        """
        Establece la conexión a la base de datos SQL Server.

        Returns:
            bool: True si la conexión fue exitosa, False en caso contrario.
        :return:
        """
        if self.conn:
            logger.info("Ya existe una conexión activa. Desconectando la anterior.")
            self.disconnect() # Cierra la conexión existente antes de intentar una nueva

            try:
                conn_str = (
                    f"DRIVER={self.driver};"
                    f"SERVER={self.server};"
                    f"DATABASE={self.database};"
                    f"UID={self.username};"
                    f"PWD={self.password}"
                )
                self.conn = pyodbc.connect(conn_str)
                logger.info(f"Conexion exitosa a la base de datos {self.database} en el servidor {self.server}")
                return True
            except pyodbc.Error as ex:
                sqlstate = ex.args[0]
                logger.error(f"ERROR al conectar a la base de datos {self.database} al servidor {self.server}")
                self.conn = None
                return False

    def disconnect(self) -> None:
        """
        Cierra la conexión a la base de datos si está abierta.
        :return:
        """
        if self.conn:
            try:
                self.conn.close()
                logger.info(f"Conexion a SQL Server base {self.database}")
            except pyodbc.Error as ex:
                logger.error(f"ERROR al cerrar la conexión: {ex}")
                # En este caso, simplemente registramos el error y continuamos.
                # No lanzamos para no interferir con la limpieza en __exit__.
            finally:
                self.conn = None

    def _get_cursor(self) -> Optional[pyodbc.Cursor]:
        """
        Método interno para obtener un cursor de la conexión actual.
        Gestiona la verificación de conexión.

        Returns:
            Optional[pyodbc.Cursor]: Un objeto cursor si la conexión está activa, None en caso contrario.
        :return:
        """
        if not self.conn:
            logger.warning("No hay conexión a la base de datos. ¡Establezca una conexión primero!")
            return None
        try:
            return self.conn.cursor()
        except pyodbc.Error as ex:
            logger.error(f"Error al obtener el cursor {ex}")
            return None

    def execute_query(self, query: str, params: Optional[Tuple[Any, ...]] = None) -> bool:
        """
        Ejecuta una consulta SQL que no devuelve resultados (INSERT, UPDATE, DELETE, DDL).
        Confirma los cambios en la base de datos.

        Args:
            query (str): La consulta SQL a ejecutar.
            params (Optional[Tuple[Any, ...]]): Una tupla de parámetros para la consulta parametrizada.
                                               Usar siempre para prevenir inyección SQL.

        Returns:
            bool: True si la consulta se ejecutó y confirmó con éxito, False en caso contrario.
        :param query:
        :param params:
        :return:
        """
        cursor = self._get_cursor()
        if cursor is None:
            return False
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.conn.commit()
            logger.info(f"Consulta ejecutada y cambios confirmados: '{query[:50]}...'")
            return True
        except pyodbc.Error as ex:
            logger.error(f"ERROR al ejecutar la consulta: '{query[:50]}...'-{ex}")
            if self.conn: # Asegurarse de que la conexión existe antes de intentar rollback
                self.conn.rollback()
                logger.warning("Se realizó un rollback de la transacción debido al error")
            return False
        finally:
            # Cierre del cursor (aunque pyodbc lo cierra automáticamente al terminar la transacción)
            if cursor:
                cursor.close()


    def fetch_data(self, query: str, params: Optional[Tuple[Any,...]] = None) -> Optional[List[Tuple[Any, ...]]]:
        """
        Ejecuta una consulta SQL SELECT y devuelve todos los resultados.

        Args:
            query (str): La consulta SELECT a ejecutar.
            params (Optional[Tuple[Any, ...]]): Una tupla de parámetros para la consulta parametrizada.

        Returns:
            Optional[List[Tuple[Any, ...]]]: Una lista de tuplas con las filas resultantes si la consulta
                                             es exitosa, o None en caso de error.
        :param query: 
        :param params: 
        :return: 
        """
        cursor = self._get_cursor()
        if cursor is None:
            return None

        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            rows = cursor.fetchall()
            logger.info(f"Datos obtenidos para la consulta: '{query[:50]}...' ({len(rows)} filas)")
            return rows
        except pyodbc.Error as ex:
            logger.error(f"ERROR al obtener datos para la consulta: '{query[:50]}...' - {ex}")
            return None
        finally:
            if cursor:
                cursor.close()
