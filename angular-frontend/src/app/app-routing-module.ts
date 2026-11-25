import { OfflineComponent } from './pages/offline/offline.component';
import { SettingsComponent } from './pages/settings/settings.component';
import { AboutComponent } from './pages/settings/about.component';
import { TrendingComponent } from './pages/trending/trending.component';
import { NgModule } from '@angular/core';
import {
  RouterModule,
  Routes,
  provideRouter,
  withInMemoryScrolling,
  withViewTransitions,
} from '@angular/router';

import { HomeComponent } from './home/home.component';
import { MangaDetailComponent } from './pages/manga-detail/manga-detail.component';
import { ReaderComponent } from './pages/reader/reader.component';
import { FollowComponent } from './pages/follow/follow.component';
import { HistoryComponent } from './pages/history/history.component';
import { GenreComponent } from './pages/genre/genre.component';
import { SearchComponent } from './pages/search/search.component';
import { NotFoundComponent } from './shared/not-found.component';
import { adminGuard, leaveAdminGuard } from './pages/admin/admin.guard';
const authPage = () => import('./pages/auth/auth-module').then((m) => m.AuthModule);

const routes: Routes = [
  { path: '', component: HomeComponent },
  {
    path: 'admin',
    canActivate: [adminGuard],
    canDeactivate: [leaveAdminGuard],
    loadComponent: () => import('./pages/admin/admin.component').then((m) => m.AdminComponent),
  },
  { path: 'comic/:id', component: MangaDetailComponent },
  { path: 'comic/:id/:chapId', component: ReaderComponent },
  { path: 'follow', component: FollowComponent },
  { path: 'history', component: HistoryComponent },
  { path: 'genre', component: GenreComponent },
  { path: 'trending', component: TrendingComponent },
  { path: 'search', component: SearchComponent },
  { path: 'account', loadChildren: authPage },
  { path: 'login', loadChildren: authPage },
  { path: 'offline', component: OfflineComponent },
  { path: 'settings', component: SettingsComponent },
  { path: 'about', component: AboutComponent },
  { path: 'oauth', loadChildren: authPage },
  { path: 'app/oauth2', redirectTo: 'oauth' },
  { path: 'forgot-password', loadChildren: authPage },
  { path: 'reset-password', loadChildren: authPage },
  { path: 'library', redirectTo: 'follow', pathMatch: 'full' },
  { path: 'library/follow', redirectTo: 'follow' },
  { path: 'library/history', redirectTo: 'history' },
  { path: 'library/offline', redirectTo: 'offline' },
  { path: 'app/sign-in', loadChildren: authPage },
  { path: 'app/sign-up', loadChildren: authPage },
  { path: 'app/forgot-password', loadChildren: authPage },
  { path: 'app/myaccount', redirectTo: 'account' },
  { path: 'app/about', redirectTo: 'about' },
  { path: 'app/settings', redirectTo: 'settings', pathMatch: 'full' },
  { path: 'app/settings/language', redirectTo: 'settings' },
  { path: 'app/settings/notification', redirectTo: 'settings' },
  { path: 'app/settings/check-network', redirectTo: 'settings' },
  { path: 'app', redirectTo: 'account', pathMatch: 'full' },
  { path: '**', component: NotFoundComponent },
];

@NgModule({
  imports: [RouterModule],
  exports: [RouterModule],
  providers: [
    provideRouter(
      routes,
      withInMemoryScrolling({ scrollPositionRestoration: 'enabled' }),
      withViewTransitions(),
    ),
  ],
})
export class AppRoutingModule {}
