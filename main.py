
import json
import random
import string

class Bank:
    database = "data.json"
    data = []  # dummy data

    with open("data.json", "r") as fs:
        data = json.load(fs)

    @classmethod
    def __update(cls):
        with open(cls.database, "w") as fs:
            fs.write(json.dumps(Bank.data))

    @classmethod
    def __generate_account(cls):
        digit = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()_", k=1)
        all = digit + alpha + special

        random.shuffle(all)
        return "".join(all)

    def CreateAccount(self):
        info = {
            "name": input("Enter the name ="),
            "age": int(input("Enter your age=")),
            "Phone": input("Enter the contact number="),
            "email": input("Enter your email id ="),
            "pin": int(input("Enter the pin=")),
            "accountNo": Bank.__generate_account(),
            "balance": 0
        }

        if info["age"] < 18 or len(str(info["pin"])) != 4:
            print("Bank account cannot be created....")
            return
        else:
            print("Bank account has been created successfully")

        for keys, value in info.items():
            print(f"{keys} :{value}")

        Bank.data.append(info)
        Bank.__update()

    def DepositeMoney(self):
        accountno = input("Enter the account number=")
        pin = int(input("Enter the pin="))

        user = [i for i in Bank.data if i["accountNo"] == accountno and i["pin"] == pin]

        if not user:
            print("User do not exists")

        else:
            amount = int(input("Enter amount to be deposited ="))

            if amount > 10000 or amount <= 0:
                print("Sorry the amount is too much to deposit")

            else:
                user[0]["balance"] += amount
                Bank.__update()
                print("Amount deposited successfully")

    def WithdrawMoney(self):
        accountno = input("Enter the account number=")
        pin = int(input("Enter the pin="))

        user = [i for i in Bank.data if i["accountNo"] == accountno and i["pin"] == pin]

        if not user:
            print("User do not exists")

        else:
            amount = int(input("Enter amount to withdraw ="))

            if amount <= 0:
                print("Invalid amount")

            elif user[0]["balance"] < amount:
                print("Insufficient funds")

            else:
                user[0]["balance"] -= amount
                Bank.__update()
                print("Amount withdrawn successfully")

    def ShowDetails(self):
        accountno = input("Enter the account number=")
        pin = int(input("Enter the pin="))

        user = []

        for i in Bank.data:
            if i["accountNo"] == accountno and i["pin"] == pin:
                user.append(i)

        if not user:
            print("No such user exists")

        else:
            for key, value in user[0].items():
                print(f"{key} : {value}")

    def UpdateDetails(self):
        accountno = input("Enter the account number=")
        pin = int(input("Enter the pin="))

        user = []

        for i in Bank.data:
            if i["accountNo"] == accountno and i["pin"] == pin:
                user.append(i)

        if not user:
            print("No such user exists")

        else:
            print("You cannot change your account number and balance")
            print("Fill the details for change or leave it empty if no change")

            new_info = {
                "name": input("Enter your new name :"),
                "age": input("Enter your new age :"),
                "email": input("Enter your updated email:"),
                "pin": input("Enter your new Pin:"),
                "Phone": input("Enter your new contact :")
            }

            if new_info["name"] == "":
                new_info["name"] = user[0]["name"]

            if new_info["age"] == "":
                new_info["age"] = user[0]["age"]

            if new_info["email"] == "":
                new_info["email"] = user[0]["email"]

            if new_info["pin"] == "":
                new_info["pin"] = user[0]["pin"]

            if new_info["Phone"] == "":
                new_info["Phone"] = user[0]["Phone"]

            new_info["accountNo"] = user[0]["accountNo"]
            new_info["balance"] = user[0]["balance"]

            if type(new_info["age"]) == str:
                new_info["age"] = int(new_info["age"])

            if type(new_info["pin"]) == str:
                new_info["pin"] = int(new_info["pin"])

            if type(new_info["Phone"]) == str:
                new_info["Phone"] = str(new_info["Phone"])

            if new_info["age"] < 18 or len(str(new_info["pin"])) != 4:
                print("Invalid age or PIN")
                return

            for i in new_info:
                if new_info[i] == user[0][i]:
                    continue
                else:
                    user[0][i] = new_info[i]

            Bank.__update()
            print("Details got updated successfully...")

    def DeleteUser(self):
        accountno = input("Enter the account number=")
        pin = int(input("Enter the pin="))

        user = []

        for i in Bank.data:
            if i["accountNo"] == accountno and i["pin"] == pin:
                user.append(i)

        if not user:
            print("No such user exists")

        else:
            check = input("Do you really want to delete your account (Y/N)")

            if check == "N" or check == "n":
                print("Bypassed")

            elif check == "Y" or check == "y":
                Bank.data.remove(user[0])
                print("User account deleted successfully")
                Bank.__update()

            else:
                print("Invalid choice")


user = Bank()

print("Press 1 for creating a new bank account")
print("Press 2 for depositing amount")
print("Press 3 for withdrawing the amount")
print("Press 4 for showing details")
print("Press 5 for updating records")
print("Press 6 for deleting the records")

choice = int(input("Enter your choice ="))

if choice == 1:
    user.CreateAccount()
    print(user.data)

elif choice == 2:
    user.DepositeMoney()

elif choice == 3:
    user.WithdrawMoney()

elif choice == 4:
    user.ShowDetails()

elif choice == 5:
    user.UpdateDetails()

elif choice == 6:
    user.DeleteUser()
