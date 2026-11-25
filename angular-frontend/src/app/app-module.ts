import { TranslationModule } from './shared/translation-module';
import { NotFoundComponent } from './shared/not-found.component';
import { CommentsComponent } from './shared/comments.component';
import { LibraryNavComponent } from './shared/library-nav.component';
import { OfflineComponent } from './pages/offline/offline.component';
import { SettingsComponent } from './pages/settings/settings.component';
import { AboutComponent } from './pages/settings/about.component';
import { TrendingComponent } from './pages/trending/trending.component';
import {
  NgModule,
  provideBrowserGlobalErrorListeners,
  provideZonelessChangeDetection,
} from '@angular/core';
import { BrowserModule } from '@angular/platform-browser';
import { FormsModule } from '@angular/forms';
import { provideHttpClient } from '@angular/common/http';

import { AppRoutingModule } from './app-routing-module';
import { App } from './app';
import { MangaCardComponent } from './shared/manga-card.component';
import { AiRecommenderComponent } from './shared/ai-recommender.component';
import { HomeComponent } from './home/home.component';
import { Header } from './layout/header/header';
import { Sidebar } from './layout/sidebar/sidebar';

import { MangaDetailComponent } from './pages/manga-detail/manga-detail.component';
import { ReaderComponent } from './pages/reader/reader.component';
import { FollowComponent } from './pages/follow/follow.component';
import { HistoryComponent } from './pages/history/history.component';
import { GenreComponent } from './pages/genre/genre.component';
import { SearchComponent } from './pages/search/search.component';

@NgModule({
  declarations: [
    App,
    NotFoundComponent,
    CommentsComponent,
    LibraryNavComponent,
    OfflineComponent,
    SettingsComponent,
    AboutComponent,

    MangaCardComponent,
    HomeComponent,
    TrendingComponent,
    Header,
    Sidebar,
    MangaDetailComponent,
    ReaderComponent,
    FollowComponent,
    HistoryComponent,
    GenreComponent,
    SearchComponent,
  ],
  imports: [BrowserModule, FormsModule, TranslationModule, AppRoutingModule, AiRecommenderComponent],
  providers: [
    provideBrowserGlobalErrorListeners(),
    provideZonelessChangeDetection(),
    provideHttpClient(),
  ],
  bootstrap: [App],
})
export class AppModule {}
