import 'package:counter_app/counter.dart';
import 'package:test/test.dart';

// MEANINGFUL TESTS — exact values, both directions.
// Each weak assertion from the broken run is replaced by an exact one:
// - value++ → value-- dies on the exact increment test (1)
// - value = 0 dies on the initial-value test
void main() {
  group('Counter', () {
    test('value starts at 0', () {
      expect(Counter().value, 0);
    });

    test('value is incremented', () {
      final counter = Counter();
      counter.increment();
      expect(counter.value, 1);
    });

    test('value is decremented', () {
      final counter = Counter();
      counter.decrement();
      expect(counter.value, -1);
    });

    test('increment then decrement returns to 0', () {
      final counter = Counter();
      counter.increment();
      counter.decrement();
      expect(counter.value, 0);
    });
  });
}
