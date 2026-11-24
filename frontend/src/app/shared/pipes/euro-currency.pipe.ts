import { Pipe, PipeTransform } from '@angular/core';

@Pipe({
  name: 'euroCurrency',
  standalone: true,
})
export class EuroCurrencyPipe implements PipeTransform {
  transform(value: number | string | null | undefined, digits = 2): string {
    const num = Number(value ?? 0);
    return (
      new Intl.NumberFormat('es-ES', {
        minimumFractionDigits: digits,
        maximumFractionDigits: digits,
      }).format(Number.isFinite(num) ? num : 0) + ' €'
    );
  }
}
