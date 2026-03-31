from abc import ABC, abstractmethod
    
class DatasetStrategy(ABC):
    """
    Contrato para variações por dataset (ex.: yellow, green).
    Cada implementação deve fornecer as SQLs específicas para:
      - montar a view de entrada (incoming_sot_view)
      - enriquecer os dados (incoming_sot_enriched)
      - chavear/particionar por chave de negócio (incoming_sot_enriched_keyed)
      - inserir no alvo SOT após o MERGE (INSERT final)

    Convenções de views (criadas/consumidas pelas estratégias):
      - {out_view}                    : incoming_sot_view (output do método incoming_sot_sql)
      - incoming_sot_enriched        : gerada por enrich_sql(...)
      - incoming_sot_enriched_keyed  : gerada por keying_sql()
      - incoming_sot_canonical       : criada fora da strategy (com comum ao pipeline)

    Assinaturas:
      - incoming_sot_sql(sor_view, dim_view, out_view) -> str
      - enrich_sql(incoming_sot_view) -> str
      - keying_sql() -> str
      - insert_sql(target_tbl) -> str
    """
    name: str

    @abstractmethod
    def incoming_sot_sql(self, sor_view: str, dim_view: str, out_view: str) -> str:
        """
        Retorna a SQL que cria a view TEMP {out_view} (ex.: 'incoming_sot'),
        a partir da view SOR ({sor_view}) e da dimensão de zonas ({dim_view}).
        """
        raise NotImplementedError

    @abstractmethod
    def enrich_sql(self, incoming_sot_view: str) -> str:
        """
        Retorna a SQL que cria a view TEMP 'incoming_sot_enriched',
        adicionando colunas auxiliares como:
          - _row_payload_hash
          - _amt_diff
          - _completeness
        """
        raise NotImplementedError

    @abstractmethod
    def keying_sql(self) -> str:
        """
        Retorna a SQL que cria a view TEMP 'incoming_sot_enriched_keyed',
        responsável por definir/ajustar a chave de negócio secundária (hash_idt2).
        Em alguns datasets (ex.: yellow) pode ser sempre NULL.
        """
        raise NotImplementedError

    @abstractmethod
    def insert_sql(self, target_tbl: str) -> str:
        """
        Retorna a SQL de INSERT final na tabela SOT ({target_tbl}),
        assumindo que o MERGE de expiração da versão vigente já foi executado.
        """
        raise NotImplementedError
