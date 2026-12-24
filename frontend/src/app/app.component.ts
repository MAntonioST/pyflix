import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CatalogItem, CreateFilmPayload, HomeResponse } from './catalog.models';
import { CatalogService } from './catalog.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css',
})
export class AppComponent implements OnInit {
  private readonly catalogService = inject(CatalogService);

  home: HomeResponse | null = null;
  loading = true;
  busy = false;
  message = '';
  filmDraft = { titulo: '', duracao_minutos: 90, classificacao_idade_minima: 12, avaliacao: 7.5 };

  ngOnInit(): void {
    this.loadHome();
  }

  loadHome(): void {
    this.loading = true;
    this.catalogService.getHome().subscribe({
      next: (data) => {
        this.home = data;
        this.loading = false;
        this.message = '';
      },
      error: () => {
        this.loading = false;
        this.message = 'Não foi possível carregar o catálogo. Confira se a API e o BFF estão ativos.';
      },
    });
  }

  addFilm(): void {
    const payload: CreateFilmPayload = { ...this.filmDraft };
    this.busy = true;
    this.catalogService.createFilm(payload).subscribe({
      next: () => {
        this.filmDraft = { titulo: '', duracao_minutos: 90, classificacao_idade_minima: 12, avaliacao: 7.5 };
        this.busy = false;
        this.loadHome();
      },
      error: () => {
        this.busy = false;
        this.message = 'Não foi possível cadastrar o filme. Verifique os dados e tente novamente.';
      },
    });
  }

  removeItem(item: CatalogItem): void {
    if (!window.confirm(`Remover “${item.titulo}” do catálogo?`)) {
      return;
    }
    this.busy = true;
    this.catalogService.deleteItem(item.identificador).subscribe({
      next: () => {
        this.busy = false;
        this.loadHome();
      },
      error: () => {
        this.busy = false;
        this.message = 'Não foi possível remover este item.';
      },
    });
  }

  duration(item: CatalogItem): number {
    return item.duracao_minutos ?? item.duracao_total_minutos ?? 0;
  }
}
