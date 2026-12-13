from tempfile import TemporaryDirectory
from pool import run

with TemporaryDirectory() as folder:
    def send(actor, command):
        reply = run(folder+"/demo.db",actor,command)
        print(actor, ">", command, "\n ",reply)
        assert reply["ok"]
        return reply["data"]

    send("scout",'PUT case/42 {"invoice":{"due":120},"note":"Customer requested a receipt."}')
    send("scout","EXTRACT case/42 invoice.due AS due/42")
    send("scout",'POST quote/42 USING due/42 "Calculate a 5% fee in dollars"')
    task = send("billing","OPEN")[0]
    claim = send("billing","TAKE "+task)
    amount = send("billing","GET "+claim["source"])["value"]
    fee = amount*5/100
    send("billing",f'DONE {task} {claim["ticket"]} AS fee/42 {fee}')
    result = send("scout","CHECK quote/42")["result"]
    assert send("scout","GET "+result)["value"] == 6
