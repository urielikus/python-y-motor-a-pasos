#include <Stepper.h>
const int stepsPerRevolution = 2048;
Stepper myStepper(stepsPerRevolution, 8, 10, 9, 11);

const int potPin = A0;
int motorSpeed = 10;
String command = "";
int direction = 0; // -1 izquierda, 0 detener, 1 derecha

void setup() {
  Serial.begin(9600);
  myStepper.setSpeed(motorSpeed);
}

void loop() {
  // Leer potenciómetro
  int potValue = analogRead(potPin);
  motorSpeed = map(potValue, 0, 1023, 1, 20);
  myStepper.setSpeed(motorSpeed);

  // Enviar velocidad
  Serial.println(motorSpeed);

  // Leer comando
  if (Serial.available()) {
    command = Serial.readStringUntil('\n');
    command.trim();
    if (command == "LEFT") direction = -1;
    else if (command == "RIGHT") direction = 1;
    else if (command == "STOP") direction = 0;
  }

  // Movimiento continuo
  if (direction == -1) {
    myStepper.step(-1); // un paso cada ciclo
  } else if (direction == 1) {
    myStepper.step(1);
  }
  delay(5);
}