int relay1 = 9;
int relay2 = 10;
char serialData;

void setup() {
  pinMode (relay1, OUTPUT);
  pinMode (relay2, OUTPUT);

  digitalWrite(relay1, LOW);
  digitalWrite(relay2, LOW);
  Serial.begin(9600);
  }

void loop() {

  if(Serial.available()>0){
     serialData = Serial.read();
      
      if(serialData == '1'){
      digitalWrite(relay1, LOW);
      delay(1);
      digitalWrite(relay2, HIGH);
      serialData = '5';}

      else if(serialData == '2'){
      digitalWrite(relay2, LOW);
      delay(1);
      digitalWrite(relay1, HIGH);
      serialData = '5';}

     else if(serialData == '0'){
      digitalWrite(relay1, LOW);
      digitalWrite(relay2, LOW);
      serialData = '5';}
      }
    }
