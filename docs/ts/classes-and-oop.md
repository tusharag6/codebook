---
sidebar_position: 9
---

# Classes & object-oriented TypeScript

TypeScript enhances ECMAScript classes with compile-time access modifiers, parameter properties, abstract classes, and strict member checks.

---

## 1. Class declarations and parameter properties

Standard class declaration requires declaring fields and initializing them in the constructor:

```typescript
class StandardChai {
  flavour: string;
  price: number;

  constructor(flavour: string, price: number) {
    this.flavour = flavour;
    this.price = price;
  }
}
```

### Parameter properties shorthand

TypeScript offers a shorthand syntax called **parameter properties**. Adding an access modifier (`public`, `protected`, `private`, or `readonly`) directly before a constructor argument automatically declares and initializes the property on the instance:

```typescript
class Chai {
  constructor(
    public flavour: string,
    public price: number,
    readonly isOrganic: boolean = true
  ) {}
}

const cup = new Chai("Ginger", 20);
console.log(cup.flavour); // "Ginger"
```

---

## 2. Access modifiers: `public`, `protected`, and `private`

Access modifiers control property and method visibility:

```typescript
class Shop {
  // Public: accessible anywhere (default)
  public shopName: string = "Chai Corner";

  // Protected: accessible within this class and subclasses
  protected secretBlendRecipe: string = "Cardamom and star anise";

  // Private: accessible only within this class
  private dailyCashVault: number = 5000;

  public getVaultBalance(): number {
    return this.dailyCashVault;
  }
}

class Branch extends Shop {
  public printRecipe(): void {
    // Valid: Subclasses can access protected members
    console.log(`Recipe: ${this.secretBlendRecipe}`);

    // Error: Cannot access private member from subclass
    // console.log(this.dailyCashVault);
  }
}
```

---

## 3. TypeScript `private` vs JavaScript `#private`

There is a fundamental difference between TypeScript's `private` keyword and ECMAScript's `#` private field syntax.

```typescript
class HybridSecurity {
  private softSecret = "compile-time only";
  #hardSecret = "runtime enclosed";

  getSecret() {
    return this.#hardSecret;
  }
}
```

### Key differences

| Feature | TypeScript `private key` | ECMAScript `#key` |
| :--- | :--- | :--- |
| **Enforcement** | Compile-time only | Native runtime enforcement |
| **Emitted JavaScript** | Normal property (`this.softSecret`) | Native private identifier (`this.#hardSecret`) |
| **Bypassable via cast?** | Yes (`(obj as any).softSecret`) | No (`obj.#key` outside the class is a syntax error before the code runs) |
| **Collision in subclasses** | Name collisions possible | Guaranteed unique slot |

Use `#private` fields when strict data encapsulation is required against malicious or accidental runtime inspection.

---

## 4. Getters and setters (accessors)

Accessors intercept property reads and writes, allowing validation or transformation:

```typescript
class ModernChai {
  // Convention: prefix underlying private storage with an underscore
  private _sugarSpoons: number = 2;

  get sugar(): number {
    return this._sugarSpoons;
  }

  set sugar(value: number) {
    if (value < 0) {
      throw new Error("Sugar cannot be negative");
    }
    if (value > 5) {
      throw new Error("Too sweet: maximum 5 spoons allowed");
    }
    this._sugarSpoons = value;
  }
}

const cup = new ModernChai();
cup.sugar = 3;       // Calls setter
console.log(cup.sugar); // Calls getter: 3
// cup.sugar = 10;   // Throws Error: Too sweet: maximum 5 spoons allowed
```

---

## 5. Static members

Static properties and methods belong to the class constructor function itself, not to individual object instances:

```typescript
class ChaiCodeCafe {
  static franchiseBrand: string = "ChaiCode Caffe";
  static minimumPrice: number = 10;

  static calculateGst(price: number): number {
    return price * 0.05;
  }
}

// Access directly on the class
console.log(ChaiCodeCafe.franchiseBrand); // "ChaiCode Caffe"
console.log(ChaiCodeCafe.calculateGst(100)); // 5
```

---

## 6. Abstract classes

An abstract class cannot be instantiated directly with `new`. It serves as a base class that defines common behavior while forcing derived subclasses to implement declared abstract methods:

```typescript
abstract class Beverage {
  constructor(public name: string) {}

  // Concrete method shared by all subclasses
  heatWater(): void {
    console.log("Heating water to 95 degrees Celsius...");
  }

  // Abstract method: subclasses MUST implement this
  abstract brew(): void;
}

class KashmiriKahwa extends Beverage {
  constructor() {
    super("Kashmiri Kahwa");
  }

  brew(): void {
    console.log("Infusing saffron, cinnamon, and crushed almonds.");
  }
}

const drink = new KashmiriKahwa();
drink.heatWater();
drink.brew();

// const beverage = new Beverage("tea"); 
// Error: Cannot create an instance of an abstract class.
```

---

## 7. Composition vs inheritance

Deep inheritance hierarchies often lead to rigid, brittle architectures. **Composition** connects small, independent modules through dependency injection:

```typescript
// Component 1: Heating module
class InductionHeater {
  powerOn(): void {
    console.log("Induction heater active.");
  }
}

// Component 2: Infuser module
class TeaInfuser {
  infuse(leaves: string): void {
    console.log(`Infusing ${leaves} leaves.`);
  }
}

// Composed Service
class ChaiMaker {
  constructor(
    private heater: InductionHeater,
    private infuser: TeaInfuser
  ) {}

  makeChai(leafType: string): void {
    this.heater.powerOn();
    this.infuser.infuse(leafType);
    console.log("Chai is ready.");
  }
}

// Usage
const maker = new ChaiMaker(new InductionHeater(), new TeaInfuser());
maker.makeChai("Darjeeling First Flush");
```
