import 'package:counter_app/main.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

// STUB TESTS — deliberately weak:
// - the first test pumps the widget and asserts nothing: flutter_test
//   passes it silently. A pump-only test proves the widget builds, not
//   that it behaves. The assertion-count gate catches it.
// - the second test only checks the initial render, never the interaction.
void main() {
  testWidgets('Counter renders without crashing', (tester) async {
    await tester.pumpWidget(const MyApp());
  });

  testWidgets('Counter shows the initial count', (tester) async {
    await tester.pumpWidget(const MyApp());
    expect(find.text('Count: 0'), findsOneWidget);
  });
}
