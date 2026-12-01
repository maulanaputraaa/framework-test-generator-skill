import 'package:counter_app/counter.dart';
import 'package:test/test.dart';

// STUB TESTS — deliberately weak. They pass, but they prove almost nothing:
// - the first test asserts only "> 0", so changing ++ to -- still passes
// - the second test is a tautology (asserts true)
// - the third test calls the code but asserts nothing — package:test passes
//   it silently (no built-in assertion detection). The assertion-count gate
//   (scripts/assertion-count.py) is what catches it.
void main() {
  group('Counter', () {
    test('value goes up after increment', () {
      final counter = Counter();
      counter.increment();
      expect(counter.value, greaterThan(0));
    });

    test('tautology placeholder', () {
      expect(true, isTrue);
    });

    test('calls the code but asserts nothing', () {
      final counter = Counter();
      counter.increment();
    });
  });
}
