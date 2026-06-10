opcodes = {
    "add": "0110011", "sub": "0110011", "slt": "0110011", "srl": "0110011", "or": "0110011", "and": "0110011",
    "addi": "0010011", "lw": "0000011", "jalr": "1100111",
    "sw": "0100011", 
    "beq": "1100011", "bne": "1100011", "blt": "1100011",
    "jal": "1101111"
}

FUNCT3 = {
    "add": "000", "sub": "000", "slt": "010", "srl": "101", "or": "110", "and": "111",
    "addi": "000", "subi": "000", "lw": "010", "jalr": "000",
    "sw": "010", "beq": "000", "bne": "001", "blt": "100",
    "mul": "000", "div": "100", "xor": "100"
}

FUNCT7 = {
    "add": "0000000", "sub": "0100000", "slt": "0000000", "srl": "0000000", "or": "0000000", "and": "0000000",
    "mul": "0000001", "div": "0000001", "xor": "0000000"
}
program_memory = {}
for addr in range(0x00000000, 0x00000100, 4):
    program_memory[addr] = 0
stack_memory = {}
for addr in range(0x00000100, 0x00000180, 4):
    stack_memory[addr] = 0
data_memory = {}
for addr in range(0x00010000, 0x00010080, 4):
    data_memory[addr] = 0
    

def dectohexa(decimal):
    zero = "0x0"
    hex = "0123456789abcdef"
    ans=""
    if decimal==0:
        return zero
    if decimal < 0:
        decimal = (decimal + (2 ** 32))  # left shift by 5 
    while decimal>0:
        rem = decimal % 16
        ans = hex[rem] + ans
        decimal //= 16

    return "0x" + ans
        

reg={}
for i in range(0,32,1):
    reg[f"x{i}"]=0
pc=0

def load_memory(address):
    if address in program_memory:
        return program_memory[address]
    elif address in stack_memory:
        return stack_memory[address]
    elif address in data_memory:
        return data_memory[address]
    else:
        print(f"Memory access error: Invalid read at {dectohexa(address)}")
        return 0

def store_memory(address, value):
    if address in stack_memory:
        stack_memory[address] = value
    elif address in data_memory:
        data_memory[address] = value
    else:
        print(f"Memory access error: Invalid write at {dectohexa(address)}")


def fetch_funct(file):
    instruct=[]
    with open(file,"r") as f:
        for l in f:
            sl = l.strip()
            if(sl):
                instruct.append(sl)
    
    return instruct

    
def binary_to_signed_decimal(number , bits):
    if(number[0]=="0"): #positive
        return int(number,2)

    if(number[0]=="1"): #negative
        number_list = list(number)
        for i in range(len(number_list)):
            if(number_list[i]=="0"):
                number_list[i]="1"
            elif(number_list[i]=="1"):
                number_list[i]="0"
        
        
        flip_number = "".join(number_list)
        ret = int(flip_number,2)+1
        return -ret
            

def decode_funt(instruct):
    global opcodes
    op = instruct[25:]
    for key,value in opcodes.items():
        if(op==value):
            type_of_instruct=key
            break
    # print(type_of_instruct)
    #R-type 
    if(type_of_instruct in ["add","sub","slt","srl","or","and"]):
        funct7, rs2 ,rs1 , funct3 , rd = instruct[:7], instruct[7:12], instruct[12:17], instruct[17:20], instruct[20:25]
        return (op, rd, funct3, rs1, rs2, funct7, None)
    
    #I-type 
    if(type_of_instruct in ["lw","addi","jalr"]):
        imm, rs1, funct3, rd = instruct[:12], instruct[12:17], instruct[17:20], instruct[20:25]
        return (op, rd, funct3, rs1, None, None, binary_to_signed_decimal(imm, 12))
    
    #S-type 
    if(type_of_instruct == "sw"):
        imm, rs2, rs1, funct3 = instruct[:7] + instruct[20:25], instruct[7:12], instruct[12:17], instruct[17:20]
        return (op, None, funct3, rs1, rs2, None, binary_to_signed_decimal(imm, 12))
    
    #B-type 
    if(type_of_instruct in ["beq","bne","blt"]):
        imm = instruct[0] + instruct[24] + instruct[1:7] + instruct[20:24] + "0"
        return (op, None, instruct[17:20], instruct[12:17], instruct[7:12], None, binary_to_signed_decimal(imm, 13))
    
    #J-type 
    if(type_of_instruct == "jal"):
        imm = instruct[0] + instruct[12:20] + instruct[11] + instruct[1:11] + "0"
        return (op, instruct[20:25], None, None, None, None, binary_to_signed_decimal(imm, 21))

    return None


def execute_funct(op , rd ,funct3 , rs1 , rs2 , funct7 , imm):
    global reg
    global pc

    #this int(rs1,2) means that for example rs1 is 00011 so this means that rs1 is stored in x{decimal(00011)} which is x3

    if rs1 is not None:
        if f"x{int(rs1, 2)}" in reg:
            rs1_value = reg[f"x{int(rs1, 2)}"]
        else:
            rs1_value = 0
    else:
        rs1_value = 0

    
    if rs2 is not None:
        if f"x{int(rs2, 2)}" in reg:
            rs2_value = reg[f"x{int(rs2, 2)}"]
        else:
            rs2_value = 0
    else:
        rs2_value = 0

    # this will tell in which register is the result being stored like x5 x6 
    if rd is not None:
        rd_name = f"x{int(rd,2)}"
    else:
        rd=None

    #R-type
    if(op=="0110011"):
        if(funct3 == "000" and funct7 == "0000000"): #add
            reg[rd_name] = rs1_value+rs2_value
        if(funct3 == "000" and funct7=="0100000"): #sub
            reg[rd_name] = rs1_value-rs2_value
    
        if(funct3=="010"): #slt
            reg[rd_name]=int(rs1_value < rs2_value)
        if funct3 == "101": #srl
            reg[rd_name] = rs1_value >> rs2_value
        if funct3 == "110": #or
            reg[rd_name] = rs1_value | rs2_value
        if funct3 == "111": #and
            reg[rd_name] = rs1_value & rs2_value
        
    
    #I-type
    if(op=="0010011"): #addi
        reg[rd_name] = rs1_value + imm
    
    elif(op=="0000011"): # lw
        addr = rs1_value + imm
        reg[rd_name]=load_memory(addr)
        # if(addr in mem):
        #     reg[rd_name]=mem[addr]
        # else:
        #     reg[rd_name]=0
        

    #S-type
    if(op=="0100011"): #sw
        addr=rs1_value+imm
        store_memory(addr,rs2_value)
    
    #B-type
    if(op=="1100011"):
        if(funct3=="000" and rs1_value == rs2_value): #beq
            return pc+imm
        if(funct3=="001" and rs1_value!=rs2_value): #bne
            return pc+imm
        if(funct3=="100" and rs1_value<rs2_value): #blt
            return pc+imm
    
    #J-type
    if(op=="1101111"): #jal
        reg[rd_name]=pc+4
        return pc+imm
    
    return pc+4

def output():
    print(f"PC(in int)={pc}")
    print(f"PC={dectohexa(pc)}")
    print("all register values:")
    # for key,value in reg.items():
    #     print(f"{key}:{value}")
    print(reg)
    
    print("\n")

def main(file):
    global pc
    instruct = fetch_funct(file)
    while(pc<len(instruct)*4):
        i = instruct[pc//4]
        decode = decode_funt(i)

        if(decode is None):
            print(f"error while decoding at pc {pc}")
            break

        op, rd, funct3, rs1, rs2, funct7, imm = decode
        new_pc = execute_funct(op, rd, funct3, rs1, rs2, funct7, imm)

        if op == "1100011" and funct3 == "000" and imm == 0: # means op is brach instruction if
            break  

        pc=new_pc

        output()
    

main("input.txt")
