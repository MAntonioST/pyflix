export interface CatalogItem {
  identificador: string;
  titulo: string;
  tipo: 'FILME' | 'SERIE';
  classificacao_idade_minima: number;
  duracao_minutos?: number;
  duracao_total_minutos?: number;
  avaliacao?: number | null;
  episodios?: Episode[];
}

export interface Episode {
  identificador: string;
  titulo: string;
  temporada: number;
  numero: number;
  duracao_minutos: number;
  classificacao_idade_minima: number;
}

export interface HomeResponse {
  total: number;
  filmes: number;
  series: number;
  catalogo: CatalogItem[];
}

export interface CreateFilmPayload {
  titulo: string;
  duracao_minutos: number;
  classificacao_idade_minima: number;
  avaliacao: number;
}
