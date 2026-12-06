import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: '',
    pathMatch: 'full',
    loadComponent: () =>
      import('./features/home/landing-page.component').then(
        (m) => m.LandingPageComponent
      ),
  },
  {
    path: 'simulador',
    loadComponent: () =>
      import('./features/simulator/simulator-page.component').then(
        (m) => m.SimulatorPageComponent
      ),
  },
  {
    path: 'impacto',
    loadComponent: () =>
      import('./features/gamification/impact-dashboard.component').then(
        (m) => m.ImpactDashboardComponent
      ),
  },
  {
    path: 'simulador-inverso',
    loadComponent: () =>
      import('./features/inverse-simulator/inverse-simulator-page.component').then(
        (m) => m.InverseSimulatorPageComponent
      ),
  },
  {
    path: 'cambios-normativos',
    loadComponent: () =>
      import('./features/policy-evolution/policy-changes-page.component').then(
        (m) => m.PolicyChangesPageComponent
      ),
  },
  { path: '**', redirectTo: '' },
];
