import 'package:counter_app/main.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

// MEANINGFUL TESTS — assert state before and after the interaction.
// The tap test kills the widget mutants the broken suite survived:
// a tap handler that does nothing leaves the text at 'Count: 0'.
void main() {
  testWidgets('Counter shows the initial count', (tester) async {
    await tester.pumpWidget(const MyApp());
    expect(find.text('Count: 0'), findsOneWidget);
    expect(find.text('Count: 1'), findsNothing);
  });

  testWidgets('Counter increments when the button is tapped', (tester) async {
    await tester.pumpWidget(const MyApp());

    await tester.tap(find.byKey(const ValueKey('increment')));
    await tester.pump();

    expect(find.text('Count: 1'), findsOneWidget);
    expect(find.text('Count: 0'), findsNothing);
  });
}
