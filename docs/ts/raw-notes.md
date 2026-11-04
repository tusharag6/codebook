why ?

function greet(name) {
conssole.log("Hello", name)
}

greet("tushar")
greet(42)

here with change in paramenter from tushar to 42, changes our expectatiion, we are expecting to print hello name, but now we are printing a number, so to fix this we use TS

TS: JS + Types

helps to recognise bugs early
get types of variable in big projecct is easy

problem in js
freedom
loose docs -> JSDOCS
developer tooling: ts make tooling more easy by recognising various states
AI: ai can make more mistakes in js as compared to ts

better developer expience, team collab

TS COde -> JS Compilation

TS Code -> lexer -> parser -> binder -> checker -> emitter/generator -> .js, .d.ts, .map

explain.....................

parser makes ast
binder makes symbol tables, parent pointer, flow nodes
checker-> syntax checks, short circuit, go through code 2times...

node, bun directly runs types because it uses emitter to strip types from ts and run js file, it doesnt cehck any types or anything....

how to setup ts..

npm i -D typescript

// then we have to install tyeps for node or react that we required

npx tsc --init -> create ts config

options in ts
target, rootdir, outdir, jsx, strict, isolcatedModules...etc...explain

compile ts: npx tsc
run: node dist/index.js

inferencing
ts infer the default data types
eg:
let drink = "chai"
let cups = 5

here cups is number and drink is string that ts infer automatically

annotation:
explicitly tell data types
let chaiFlavour: string = "masala chai"
chaiFlovour = "ginger tea"
chaiFlavour = 42 -> invalid

Union
let subs: number | string = '1M' (default data types)

let apiRequestStatus: 'pending' | 'success' | 'error' = 'pending'

apiResquestStatus = 'done' -> error

any
any means ts can infer any value
let orders = ['12', '20','28','42']
let currentOrder; (here type is any)

for(let order of orders) {
if(order === '28') {
currentOrder = order
break
}
}

console.log(currentOrder) (here type is String | undefined)

currentOrder = 28 (We can do this, because its type is any)

avoid using any

unknown types: any vs unknown....explain

type narrowing & type guard
function getChai(kind: string | number) {
if (typeof kind === 'string') {
return `Making ${kind} chai...`
}
return `chai order: ${kind}`
}

here in if statement we are using it as string and can use their methods, and in
outside if return status it is number, and use their method, so we are narrowing types

similary we can truthy value, exhuastive cheks... give example of each
exhaustive check
function orderChai(size: "small" | "medium" | "large" | number) {
if (size === "small") {
return `small cutting chai`;
}

if (size === "medium" || size === "large") {
return `make extra chai`;
}
return `return chai order #${size}`;
}

```js
class KulhadChai {
serve() {
return `serving kulhad chai`;
}
}

class Cutting {
serve() {
return `serving cutting chai`;
}
}

function server(chai: KulhadChai | Cutting) {
if (chai instanceof KulhadChai) {
return chai.serve(); // here we are sure that .serve method is from KulhadChai class
}
}
```

custom type and type narrowing

```js
type ChaiOrder = {
  type: string;
  sugar: number;
};

function isChaiOrder(obj: any): obj is ChaiOrder {
  return (
    typeof obj === "object" &&
    obj !== null &&
    typeof obj.type === "string" &&
    typeof obj.sugar === "number"
  );
}

function serveOrder(item: ChaiOrder | string) {
  if (isChaiOrder(item)) {
    return `serving ${item.type} chai with ${item.sugar} sugar`;
  }

  return `serving custom chai: ${item}`;
}
```

```js
type MasalaChai = { type: "masala", spiceLevel: number }
type ElaichiChai = { type: "masala", aroma: number }
type GingerChai = { type: "masala", amount: number }

type Chai = MasalaChai | GingerChai | ElaichiChai

function MakeChai(order: Chai) {
  switch (order.type) {
    case "masala":
      return `masala chai`
      break;
    case "elaichi":
  case "ginger"
  }
}

```

type assertion

what is it and why ?

```js
type Book = {
  name: string
}

let bookString = '{"name":"mistborn"}'
let bookObject = JSON.parse(bookString) as Book
```

```js
const inputElement = document.getElementById("username") as HTMLInputElement
```

```js
try { } catch (error: any) {
  console.log(error.message) // here we donot know proper types of error and if error contains a message field or not
}

try { } catch (error) {
  if (error instanceof Error) {
    console.log(error.message)
  }
  console.log("Error", error)
}
```

never
type Role = "admin" | "user"

function redirectBasedOnRole(role: Role): void {
if (role === "admin") { }
if (role === "user") { }
role; // here role data type is never
}

Type

```js
function makeChai(order: { type: string, sugar: number, strong: boolean }) {
  console.log(order)
}

function serveChai(order: { type: string, sugar: number, strong: boolean }) {
  console.log(order)
}

// here we are using same parameters for both function, so we can extract it and make it a type and use that type

type ChaiOrder = { type: string, sugar: number, strong: boolean }


function makeChai(order: ChaiOrder) {
  console.log(order)
}

function serveChai(order: ChaiOrder) {
  console.log(order)
}
```

Interface
type TeaRecipe = {
water: number;
milk: number;
};

class MasalaChai implements TeaRecipe {
water = 100;
milk = 50
}

type CupSize = "small" | "large"

class Chai implements CupSize{
// not possible, only allowed to use type with basic data type not literal types, union, etc
// A class can only implement an object type or intersection of object types with statically known members.
}

```js
type TeaRecipe = {
  water: number;
  milk: number;
};

class MasalaChai implements TeaRecipe {
  water = 100;
  milk = 50;
}

interface CupSize {
  size: "small" | "large";
}
class Chai implements CupSize {
  size: "small" | "large" = "large";
}
```

also union type is not implemnet in class, use interface

intersection

```js
type BaseChai = { teaLevaed: number }
type Extra = { masala: number }

type MasalaChai = BaseChai & Extra

const cup: MasalaChai = {
  teaLeaved: 2,
  masala: 1
}
```

Objects in TS

let tea: {
name: string;
price: number;
isHot: boolean;
};

tea = {
name: "Ginger Tea",
price: 25,
isHot: true,
};

type Cup = { size: string };
let smallCup: Cup = { size: "200ml" };

let bigCup = { size: "500ml", material: "steel" };
smallCup = bigCup; // why this works as smallCup is of type Cup and doesnt contain materials?

// splitting data types
type Item = { name: string, quantity: number }
type Address = { street: string, pin: number }

type Order = {
id: string,
items: Item[],
address: Address
}

type Chai {
name: string,
price: number,
isHot: boolean
}

const updateChai = (updates: Partial<Chai>) => {
console.log("updating chai with", updateChai)
}

updateChai({ price: 25 })
updateChai({ isHot: false })
updateChai({}) // we can pass empty object which may not be necessary expectation of it

// opposite of partial is required
//
//
// pick
type Chai = {
name: string,
price: number,
isHot: boolean,
ingredients: string[]
}

type BasicChaiInfo = Pick<Chai, "name" | "price">

const chaiInfo: BasicChaiInfo = {
name: "lemon tea"
price: 30
}

// there is one more: omit
//
type Chai = {
name: string,
price: number,
isHot: boolean,
secretIngredients: string[]
}

type ChaiInfo = Omit<Chai, "secretIngredients" >

functions in ts
function makeChai(type: string, cups: number) {
console.log(`making ${cups} cups of ${type}`);
}

makeChai("masala", 2)

function getChaiPrice(): number {
return 25
}

// optional and default parameters
/
function orderChai(type?: string)

function orderChai(type: string = "Masala")

// generally we write optional and defaultp parameters at end of all parameter: standard
//

array, tuples and enums

const chaiFlavours: string[] = ["masala", "adrak"]
const chaiPrice: number[] = [10, 20]

const rating: Array<number> = [4.5, 5.0]

type Chai = {
name: string,
price: number
}

const menu: Chai[] =[
{ name: "masala", price: 15 }
{ name: "adrak", price: 25 }
]

const cities: readonly string[] = ["Delhi", "Jaipur"]
// cities.push("pune") //not possible

const table: number[][] = [
[1, 2, 3],
[4,5,6]
]

// tuple
let chaiTuple: [string, number]
chaiTuple = ["masala", 20]
// chaiTuple = [20, "masala"] not possible

let userInfo: [string, number, boolean?]
userInfo = ["tushar", 100]
userInfo = ["tushar", 100, true]

const location: readonly [number, number] = [28.66, 32.33]

// named tuples
const chaiItems: [name: string, price: number] = ["masala", 25]

// gotchas
let t: [string, number] = ["chai", 10]
t.push("abcd")
// here we can push anything like this

// enum
enum CupSize {
SMALL, MEDIUM, LARGE
}

const size = CupSize.LARGE

// incremental enum
//
enum Status {
PENDING = 100,
SERVED, //101
CANCELLED //102
}

enum ChaiType {
MASALA = "masala",
GINGER = "ginger"
}
function makeChai(type: ChaiType) {
console.log(....)
}

makeChai(ChaiType.GINGER)
// makeChai("masala")
//

oop in ts
class Chai {
flavour: string;
price: number;

constructor(flavour: string, price: number) {
this.flavour = flavour;
this.price = price;
}
}

const masalaChai = new Chai("Ginger", 20);

// access modifier
// explain public private and protected
//
class Chai {
public flavour: string = "Masala";

private secretIngredients = "cardamom";

reveal() {
return this.secretIngredients;
}
}

class Shop {
protected shopName = "chai corner";
}

class Branch extends Shop {
getName() {
return this.shopName;
}
}
class Wallet {
#balance = 100;
// another way to declare private

getBalance() {
return this.#balance;
}
}

// readonly fields
// controlled gates: getter, setter

class ModerChai {
private _sugar = 2; // used _ before vvar name as a convention for provate vvar

get sugar() {
return this._sugar;
}

set sugar(value: number) {
if (value > 5) throw new Error("too sweet");
this._sugar = value;
}
}

const c = new ModerChai();
c.sugar = 3;

// static members
//
//
class EkChai {
static shopName = "chaicode caffe";
constructor(public flavour: string) {}
}

console.log(EkChai.shopName);

// abstract class
abstract class Drink {
abstract make(): void;
}

class MyChai extends Drink {
make() {}
}

// composition
//
class Heater {
heat() {}
}

class ChaiMaker {
constructor(private heater: Heater) {}

make() {
this.heater.heat();
}
}

interfaces and generics
interface DiscounrCalculator {
(price: number): number;
}

const apply50: DiscounrCalculator = (p) => p * 0.5;

interface TeaMachine {
start(): void;
stop(): void;
}

const machine: TeaMachine = {
start() {
console.log();
},
stop() {
console.log();
},
};

// this type of interfaces is very common in mobile dev, ios or android, eg a camera interface, contain opencamera, close, click photo, etc...
//
// index signature
interface ChaiRatings {
[flavour: string]: number;
}

const ratings: ChaiRatings = {
masala: 4.5,
ginger: 4.9,
};

// suppose we have interface of same number multiples, one came from 3rd party lib, one is your own
interface User {
name: string;
}

interface User {
age: number;
}

// const u: User = {
// name: "tushar",
// };
// Property 'age' is missing in type '{ name: string; }' but required in type 'User'.
// here both interfaces ccombine\
//
const u: User = {
name: "tushar",
age: 23,
};

// interface extends
interface A {
a: string;
}
interface B {
b: string;
}

interface C extends A, B {}

// Generics
function wrapInArray<T>(item: T): T[] {
return [item];
}

wrapInArray("masala tea");
wrapInArray(42);
wrapInArray({
flavour: "ginger",
});

function pair<A, B>(a: A, b: B): [A, B] {
return [a, b];
}

pair("masala tea", 20);
pair("masala", { flavour: "ginger" });

interface Box<T> {
content: T;
}

// const numberBox : Box<number> = {content: "qw"} //error
const numberBox: Box<number> = { content: 10 };
const numberBox2: Box<string> = { content: "abcd" };

// real world use case
interface ApiPromise<T> {
status: number;
data: T;
}

const res: ApiPromise<{ flavor: string }> = {
status: 200,
data: { flavor: "ginger" },
};

---

type declaration/.d.ts
// explain

axios
import axios from "axios"
import type {AxiosResponse} from "axios"
interface Todo {
userId: number;
id: number;
title: string;
completed: boolean;
}

const fetchData = async () => {
try {
const respose: AxiosResponse<Todo> await axios.get("https://jsonplaceholder.typicode.com/todos/1")
console.log("Todo", respose.data)
} catch (error) {
if (axios.isAxiosError(error)) {
console.log("Axios Error", error.message)
if (error.response) {
console.log(error.response.status)
}
}
}
}

with fetch
interface Todo {
userId: number;
id: number;
title: string;
completed: boolean;
}

const fetchData = async () => {
try {
const respose= await fetch("https://jsonplaceholder.typicode.com/todos/1")
if (!response.ok) {
throw new Error(`http error ${response.status}`)

    }
    const data = await .....

} catch (error) {

}
}

ts in react:
give various examples....

in states, in props, children, forms, events, hooks or in other as needed........
