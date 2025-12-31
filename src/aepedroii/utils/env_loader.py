import logging
import os

from pathlib import Path

from dotenv import load_dotenv

from aepedroii.utils.singleton import SingletonMeta

# Configurar logger
logger = logging.getLogger(__name__)


class EnvLoader(metaclass=SingletonMeta):
    """Singleton para carregamento de variáveis de ambiente e secrets.

    Esta classe fornece uma interface unificada para acessar variáveis de ambiente,
    secrets do Docker e valores de arquivos .env com cache, validação e conversão de tipos.
    """

    def __init__(self, env_file: str | Path | None = None):
        """Inicializa o carregador de ambiente.

        Args:
            env_file: Caminho opcional para arquivo .env.
                     Se None, usa o comportamento padrão do python-dotenv.
        """
        self._secrets_cache: dict[str, str] = {}

        if env_file:
            env_path = Path(env_file)
            if env_path.exists() and env_path.is_file():
                load_dotenv(env_path, override=False)
                logger.info(f"Arquivo .env carregado: {env_path}")
            else:
                logger.warning(f"Arquivo .env não encontrado ou inválido: {env_path}")
                load_dotenv(override=False)
        else:
            load_dotenv(override=False)

        logger.debug("EnvLoader inicializado")

    def _str_to_bool(self, value: str) -> bool:
        """Converte string para boolean de forma segura.

        Args:
            value: String a ser convertida para booleano.

        Returns:
            Valor booleano correspondente.

        Raises:
            ValueError: Se o valor não puder ser convertido para booleano.
        """
        if not isinstance(value, str):
            value = str(value)

        true_values = {"true", "1", "yes", "y", "on", "t", "sim", "s"}
        false_values = {"false", "0", "no", "n", "off", "f", "não", "nao"}

        normalized = value.lower().strip()

        if normalized in true_values:
            return True
        elif normalized in false_values:
            return False
        else:
            error_msg = (
                f"Valor booleano inválido: '{value}'. Valores aceitos: {true_values | false_values}"
            )
            logger.error(error_msg)
            raise ValueError(error_msg)

    def get_env(self, env_var: str, default: str = "", convert_to_bool: bool = False) -> str | bool:
        """Retorna variável de ambiente com valor padrão.

        Args:
            env_var: Nome da variável de ambiente.
            default: Valor padrão se a variável não existir.
            convert_to_bool: Se True, converte o valor para booleano.

        Returns:
            Valor da variável de ambiente ou default.
        """
        content = os.environ.get(env_var)

        if content is None:
            logger.debug(f"Variável {env_var} não encontrada, usando valor padrão: '{default}'")
            content = default

        if convert_to_bool:
            if not isinstance(content, str):
                content = str(content)
            return self._str_to_bool(content)

        return str(content)

    def get_docker_secrets(self, env_var: str) -> str:
        """Retorna secret de arquivo Docker com cache.

        Args:
            env_var: Nome da variável que contém o caminho para o secret file.

        Returns:
            Conteúdo do arquivo secret ou string vazia se não encontrado.
        """
        # Verifica cache primeiro
        if env_var in self._secrets_cache:
            logger.debug(f"Secret {env_var} encontrado no cache")
            return self._secrets_cache[env_var]

        content = ""
        try:
            file_path = self.get_env(env_var)
            if file_path and Path(file_path).exists():
                with open(file_path, encoding="utf-8") as file_object:
                    content = file_object.read().strip()
                    # Armazena no cache
                    self._secrets_cache[env_var] = content
                    logger.debug(f"Secret {env_var} lido do arquivo: {file_path}")
            else:
                logger.debug(f"Secret file não encontrado para {env_var}: '{file_path}'")
        except (OSError, PermissionError) as e:
            logger.error(f"Erro de I/O ao ler secret {env_var}: {e}")
        except Exception as e:
            logger.exception(f"Erro inesperado ao ler secret {env_var}: {e}")

        return content

    def get_secrets_or_env(
        self,
        env_var: str,
        default: str = "",
        convert_to_bool: bool = False,
        required: bool = True,
    ) -> str | bool:
        """Retorna secret de arquivo ou variável de ambiente.

        Prioriza secrets do Docker, com fallback para variáveis de ambiente.

        Args:
            env_var: Nome da variável/secret.
            default: Valor padrão se não encontrado e não required.
            convert_to_bool: Se True, converte o valor para booleano.
            required: Se True, levanta exceção se o valor não for encontrado.

        Returns:
            Valor da variável/secret.

        Raises:
            ValueError: Se required=True e o valor não for encontrado.
        """
        # Tenta obter do secret do Docker primeiro
        value = self.get_docker_secrets(env_var)

        # Se não encontrou no secret, tenta variável de ambiente
        if not value:
            value = self.get_env(env_var, default, convert_to_bool)
            logger.debug(f"Usando variável de ambiente para {env_var}")
        else:
            logger.debug(f"Usando secret do Docker para {env_var}")

        # Verifica se o valor é inválido (vazio ou apontando para path de secret)
        is_invalid = (
            not value
            or not str(value).strip()
            or (isinstance(value, str) and "/run/secrets/" in value)
        )

        if required and is_invalid:
            error_msg = f"Secret/variável '{env_var}' não encontrada ou inválida"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Se não é required e é inválido, retorna default
        if is_invalid and not required:
            logger.warning(f"Secret/variável '{env_var}' não encontrada, usando default")
            return default if not convert_to_bool else self._str_to_bool(default)

        return value

    def env_list(self, key: str, default: str = "", delimiter: str = ",") -> list[str]:
        """Converte uma variável de ambiente em uma lista.

        Args:
            key: Nome da variável de ambiente.
            default: Valor padrão se a variável não existir.
            delimiter: Separador para dividir a string (padrão: vírgula).

        Returns:
            Lista de strings.
        """
        value = self.get_env(key, default)
        if not value:
            return []

        return [item.strip() for item in value.split(delimiter) if item.strip()]

    def get_int(self, env_var: str, default: int = 0) -> int:
        """Obtém uma variável de ambiente como inteiro.

        Args:
            env_var: Nome da variável de ambiente.
            default: Valor padrão se a variável não existir ou for inválida.

        Returns:
            Valor inteiro.
        """
        try:
            value = self.get_env(env_var, str(default))
            return int(value)
        except (ValueError, TypeError) as e:
            logger.warning(
                f"Erro ao converter {env_var}='{value}' para int: {e}. Usando default: {default}"
            )
            return default

    def get_float(self, env_var: str, default: float = 0.0) -> float:
        """Obtém uma variável de ambiente como float.

        Args:
            env_var: Nome da variável de ambiente.
            default: Valor padrão se a variável não existir ou for inválida.

        Returns:
            Valor float.
        """
        try:
            value = self.get_env(env_var, str(default))
            return float(value)
        except (ValueError, TypeError) as e:
            logger.warning(
                f"Erro ao converter {env_var}='{value}' para float: {e}. Usando default: {default}"
            )
            return default

    def env_dict(self, key: str, default: str = "", delimiter: str = ",") -> dict[str, str]:
        """Converte variável no formato 'key1=value1,key2=value2' em dicionário.

        Args:
            key: Nome da variável de ambiente.
            default: Valor padrão se a variável não existir.
            delimiter: Separador entre pares chave-valor (padrão: vírgula).

        Returns:
            Dicionário com os pares chave-valor.
        """
        value = self.get_env(key, default)
        if not value:
            return {}

        result = {}
        for item in value.split(delimiter):
            item = item.strip()
            if "=" in item:
                k, v = item.split("=", 1)
                result[k.strip()] = v.strip()
            elif item:  # Se não tem '=', adiciona como chave com valor vazio
                result[item] = ""

        return result

    def clear_secrets_cache(self) -> None:
        """Limpa o cache de secrets."""
        self._secrets_cache.clear()
        logger.debug("Cache de secrets limpo")

    def reload_env(self, env_file: str | Path | None = None) -> None:
        """Recarrega as variáveis de ambiente.

        Args:
            env_file: Caminho opcional para arquivo .env.
        """
        self.clear_secrets_cache()
        os.environ.clear()

        if env_file:
            env_path = Path(env_file)
            if env_path.exists() and env_path.is_file():
                load_dotenv(env_path, override=True)
                logger.info(f"Variáveis de ambiente recarregadas de: {env_path}")
            else:
                logger.warning(f"Arquivo .env não encontrado: {env_path}")
                load_dotenv(override=True)
        else:
            load_dotenv(override=True)

        logger.info("Variáveis de ambiente recarregadas")

    def get_all_env_vars(self) -> dict[str, str]:
        """Retorna todas as variáveis de ambiente carregadas.

        Returns:
            Dicionário com todas as variáveis de ambiente.
        """
        return dict(os.environ)

    def is_set(self, env_var: str) -> bool:
        """Verifica se uma variável de ambiente está definida e não vazia.

        Args:
            env_var: Nome da variável de ambiente.

        Returns:
            True se a variável está definida e não vazia, False caso contrário.
        """
        value = os.environ.get(env_var)
        return value is not None and value.strip() != ""


loader: EnvLoader = EnvLoader()
