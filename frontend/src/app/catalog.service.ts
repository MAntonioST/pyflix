import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { CreateFilmPayload, HomeResponse } from './catalog.models';

@Injectable({ providedIn: 'root' })
export class CatalogService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = '/api/v1';

  getHome(): Observable<HomeResponse> {
    return this.http.get<HomeResponse>(`${this.baseUrl}/home`);
  }

  createFilm(payload: CreateFilmPayload): Observable<unknown> {
    return this.http.post(`${this.baseUrl}/catalogo/filmes`, payload);
  }

  deleteItem(identifier: string): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/catalogo/${identifier}`);
  }
}
